'''
Project Name: Death Star Disable
File Name: items.py
Date: 24 May 2025
Description: Defines all the items in the game, including their behavior, appearance, and interactions. Also includes tooltips, buttons, puzzles, and other interactive elements.
'''

from settings import *
from inventory import *
from random import uniform, randrange
from math import tau, sin
from entities import *
import ast


# Load sound effects for bullets
BULLET_SOUND = pygame.mixer.Sound(join(BASE_DIR, "audio", "shoot.wav"))
BULLET_SOUND.set_volume(0.3)  # optional: tweak the volume (0.0–1.0)


class Tooltip:
    """
    Tooltip for displaying item names when hovered.
    """

    # Font and colors
    PADDING = 5
    BG_COLOR = (30, 30, 30, 200)
    TEXT_COLOR = (255, 255, 255)
    FONT = pygame.font.Font(join(BASE_DIR, "assets", "VCR_OSD_MONO_1.001.ttf"), 20)

    # Initializes the tooltip with a target sprite and text.
    def __init__(self, target_sprite, text):
        self.target = target_sprite
        self.text = text
        self.image = self.FONT.render(text, True, self.TEXT_COLOR)
        w, h = self.image.get_size()
        self.bg = pygame.Surface(
            (w + 2 * self.PADDING, h + 2 * self.PADDING), pygame.SRCALPHA
        )
        self.bg.fill(self.BG_COLOR)
        self.bg.blit(self.image, (self.PADDING, self.PADDING))

    # Draws the tooltip at the mouse position, offset slightly.
    def draw(self, surface):
        mx, my = pygame.mouse.get_pos()
        surface.blit(self.bg, (mx + 10, my + 10))

# A button that toggles the room shadow when clicked.
class LightButton(pygame.sprite.Sprite):
    """A world‐placeable button that toggles the room shadow."""
    def __init__(self, pos, image_surf, groups, game):
        super().__init__(groups)
        self.game = game
        self.image = image_surf
        self.rect  = self.image.get_rect(center=pos)
        # no `ground` attribute → drawn as an object in AllSprites.draw

    def press(self):
        self.game.room_visible = not self.game.room_visible

# A simple sprite that can be used for various purposes, like decoration or background elements.
class Sprite(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.ground = True

# A collision sprite that can be used for collision detection in the game world.
class CollisionSprite(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft=pos)
        

# A generic item that can be placed in the world, with floating animation and tooltip.
class Item(pygame.sprite.Sprite):
    WORLD_WIDTH = 50

    def __init__(self, name, image, pos, groups):
        super().__init__(groups)
        self.name = name
        self.base_image = image

        # scale world sprite to consistent width
        orig_w, orig_h = image.get_size()
        scale = self.WORLD_WIDTH / orig_w
        self.image = pygame.transform.scale(image, (self.WORLD_WIDTH, int(orig_h * scale)))
        self.rect = self.image.get_rect(topleft=pos)

        self.base_y = self.rect.y
        self.float_timer = 0
        self.float_phase = uniform(0, tau)  # random phase between 0 and 2π

        self.tooltip = Tooltip(self, name)
        icon_sz = Inventory.SLOT_SIZE - 8
        self.icon = pygame.transform.scale(self.image, (icon_sz, icon_sz))

    # Updates the floating animation by modifying the vertical position based on a sine wave.
    def update(self, dt):
        self.float_timer += dt
        float_range = 4
        float_speed = 4
        offset = sin(self.float_timer * float_speed + self.float_phase) * float_range
        self.rect.y = self.base_y + offset

    def draw(self, surface):
        surface.blit(self.image, self.rect.topleft)
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            self.tooltip.draw(surface)

# A small star that blinks on and off at random intervals.    
class Star:
    """A little square star that blinks on/off."""
    SIZE = 2  # 2×2 pixels

    def __init__(self, screen_w, screen_h):
        # Random position anywhere on screen
        self.x = randrange(0, screen_w)
        self.y = randrange(0, screen_h)
        # Timer and interval for blinking
        self.timer = 0.0
        self.interval = uniform(0.1, 1.0)  # seconds between toggles
        self.visible = True

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.interval:
            self.visible = not self.visible
            self.timer = 0.0
            # randomize next interval a bit
            self.interval = uniform(0.1, 1.5)

    def draw(self, surface):
        if self.visible:
            # draw a small white square
            rect = pygame.Rect(self.x, self.y, self.SIZE, self.SIZE)
            pygame.draw.rect(surface, (255, 255, 255), rect)
            
class Keycard(Item):
    """
    A special item represented by a colored rectangle that can unlock doors.
    """

    COLOR = (255, 215, 0)  # gold
    SIZE = (20, 12)

    def __init__(self, name, pos, groups):
        # generate a simple rectangle surface for the keycard
        surf = pygame.Surface(self.SIZE).convert_alpha()
        surf.fill(self.COLOR)
        super().__init__(name, pygame.image.load(join(BASE_DIR, "images", "keycard", "card.png")).convert_alpha(), pos, groups)
        

# A bullet that moves in a direction and can collide with enemies or the player.
class Bullet(pygame.sprite.Sprite):
    """
    A simple circular bullet moving in a direction.
    """

    SPEED = 800
    RADIUS = 5

    def __init__(self, pos, direction, groups, collision_sprites, damage=50):
        super().__init__(groups)
        
        # Play bullet sound effect
        BULLET_SOUND.play()

        self.obstacles = collision_sprites
        diameter = self.RADIUS * 2
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        pygame.draw.circle(
            self.image, (255, 0, 0), (self.RADIUS, self.RADIUS), self.RADIUS
        )
        self.rect = self.image.get_frect(center=pos)
        self.direction = direction.normalize()
        self.speed = self.SPEED * self.direction
        self.group = groups[0]
        
        self.damage = damage

    # Updates the bullet's position based on its speed and checks for collisions with other sprites.
    def update(self, dt):
        self.rect.x += self.speed.x * dt
        self.rect.y += self.speed.y * dt

        for item in self.group:
            if item is not self and hasattr(item, "rect") and hasattr(item, "kill"):
                if item.rect.colliderect(self.rect):
                    if isinstance(item, Enemy):
                        # hitting an enemy (player bullet)
                        item.health -= self.damage
                        if item.health <= 0:
                            item.destroy()
                    elif isinstance(item, Player):
                        # hitting the player (enemy bullet)
                        item.health -= self.damage

                    else:
                        item.kill()
                    self.kill()
                    break
        
        # Check for collisions with obstacles
        for sprite in self.obstacles:
            if sprite.rect.colliderect(self.rect):
                # if we hit a collision sprite, remove ourselves
                self.kill()
                break

        if dt > 0.1:
            if (
                self.rect.x < 0
                or self.rect.x > WINDOW_WIDTH
                or self.rect.y < 0
                or self.rect.y > WINDOW_HEIGHT
            ):
                self.kill()
                
                
class Interactable(pygame.sprite.Sprite):
    """
    A world‐placeable interactive object that switches its image and runs a callback when clicked.
    Parameters from TMX object:
      - itemSize: string repr of a tuple, e.g. "(64, 64)"
      - initImageUrl: path under images/player/, or empty for blue rect
      - postImageUrl: path under images/player/, or empty for red rect
      - callback: a function/lambda to execute on click
      - once: bool, if True only allow one click; if False allow repeated clicks
    """
    def __init__(self, pos, size_str, init_image_url, post_image_url, callback, groups, once=True):
        super().__init__(groups)
        # store once‐only behavior flag
        self.once = once
        self._clicked = False

        # parse size string into tuple
        w, h = ast.literal_eval(size_str)

        # load initial image or fallback to blue rect
        if init_image_url:
            img_path = join("images", "interactable", init_image_url)
            self.init_image = pygame.image.load(img_path).convert_alpha()
            self.init_image = pygame.transform.scale(self.init_image, (w, h))
        else:
            self.init_image = pygame.Surface((w, h), pygame.SRCALPHA)
            self.init_image.fill((0, 0, 255))

        # load post‐click image or fallback to red rect
        if post_image_url:
            img_path = join("images", "interactable", post_image_url)
            self.post_image = pygame.image.load(img_path).convert_alpha()
            self.post_image = pygame.transform.scale(self.post_image, (w, h))
        else:
            self.post_image = pygame.Surface((w, h), pygame.SRCALPHA)
            self.post_image.fill((255, 0, 0))

        # initial display state
        self.image = self.init_image
        self.rect = self.image.get_rect(topleft=pos)

        # store callback
        self._callback = callback

    def click(self):
        """
        Handle a click:
          - if once=True, only fire on the first click
          - if once=False, fire every click
        Always swaps to post_image.
        """
        # allow if we haven't clicked yet OR if repeated clicks are allowed
        if not self._clicked or not self.once:
            # mark clicked if we're in once‐only mode
            if self.once:
                self._clicked = True

            # swap image
            if self.once:
                print("Already clicked once, not swapping image again.")
                self.image = self.post_image

            # execute callback
            if callable(self._callback):
                self._callback()
                
class Chest(pygame.sprite.Sprite):
    """A simple chest that, when clicked, spawns whichever item you passed in."""
    SIZE = (64, 64)

    def __init__(
        self,
        pos,
        groups,
        game,
        spawn_item_location,
        item_class,
        closed_image_path,
        opened_image_path,
        *item_args
    ):
        """
        pos: world-topleft
        groups: tuple of sprite groups (e.g. (all_sprites, chest_sprites))
        game: your Game instance, to get at all_sprites & item_sprites
        spawn_item_location: "LEFT", "RIGHT", "UP", or "DOWN"
        item_class: the class to instantiate on open (e.g. Keycard, Gun, etc.)
        closed_image_path/opened_image_path: file paths for the two chest sprites
        *item_args: any positional args that item_class.__init__ needs
        """
        super().__init__(groups)
        self.game = game
        self.item_class = item_class
        self.item_args = item_args
        self.spawn_item_location = spawn_item_location

        # load & scale the two images
        self.image_closed = pygame.image.load(closed_image_path).convert_alpha()
        self.image_closed = pygame.transform.scale(self.image_closed, self.SIZE)

        self.image_opened = pygame.image.load(opened_image_path).convert_alpha()
        self.image_opened = pygame.transform.scale(self.image_opened, self.SIZE)

        # start closed
        self.image = self.image_closed
        self.rect  = self.image.get_rect(topleft=pos)
        self.is_open = False

    # Opens the chest, spawns the item, and switches to the opened image.
    def open(self):
        if self.is_open:
            return
        self.is_open = True

        # spawn the item at chest's topleft
        if self.spawn_item_location == "LEFT":
            spawn_pos = (self.rect.x - 64, self.rect.y + 16)
        elif self.spawn_item_location == "RIGHT":
            spawn_pos = (self.rect.x + 64, self.rect.y + 16)
        elif self.spawn_item_location == "UP":
            spawn_pos = (self.rect.x + 16, self.rect.y - 64)
        elif self.spawn_item_location == "DOWN":
            spawn_pos = (self.rect.x + 16, self.rect.y + 64)
        else:
            spawn_pos = (self.rect.x, self.rect.y)

        # instantiate the item in the appropriate groups
        self.item_class(
            *self.item_args,
            pos=spawn_pos,
            groups=(self.game.all_sprites, self.game.item_sprites)
        )

        # switch to opened image
        self.image = self.image_opened


class Gun(Item):
    """
    A firearm item that can shoot bullets.
    """
    
    def __init__(self, name, pos, groups, collision_groups):
        # load gun image
        image = pygame.image.load(join(BASE_DIR, "images", "gun", "gun.png")).convert_alpha()
        super().__init__(name, image, pos, groups)
        self.collision_groups = collision_groups

    def fire(self, origin, target, groups, ):
        Bullet(origin, target - pygame.math.Vector2(origin), groups, self.collision_groups)

    def input(self, event, player_center, world_offset, groups):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            # Get mouse position for aiming direction
            origin = pygame.math.Vector2(player_center)
            target = pygame.math.Vector2(pygame.mouse.get_pos()) - world_offset
            self.fire(origin, target, groups)
            
class Puzzle(Interactable):
    # do not allow for image to change on click, but add a solve() method that changes the image after solving
    
    def __init__(self, pos, size_str, init_image_url, post_image_url, callback, groups, once=False):
        super().__init__(pos, size_str, init_image_url, post_image_url, callback, groups, once)
        self.solved = False
    def click(self):
        """
        Handle a click:
          - if once=True, only fire on the first click
          - if once=False, fire every click
        Does not swap image, but calls solve() if not already solved.
        """
        # allow if we haven't clicked yet OR if repeated clicks are allowed
        if not self._clicked or not self.once:
            # mark clicked if we're in once‐only mode
            if self.once:
                self._clicked = True

            # execute callback
            if callable(self._callback):
                self._callback()
                
    def solve(self):
        """
        Call this to mark the puzzle as solved.
        Changes the image to post_image.
        """
        if not self.solved:
            print("Puzzle solved!")

            self.solved = True
            self.image = self.post_image
            # reset clicked state if we want to allow re-solving
            if not self.once:
                self._clicked = False
                
                
class Door(pygame.sprite.Sprite):
    """
    A door that can be unlocked with a keycard, represented by an image
    that slides up first, then fades out when opened.
    """
    SLIDE_DURATION = 0.8  # seconds to slide up
    FADE_DURATION  = 0.5  # seconds to fade out
    ALPHA_OPEN     = 255  # fully opaque at start of fade

    def __init__(self, pos, size, groups, collision_sprites, door_group):
        super().__init__(groups)
        # load and scale door image
        raw_img = pygame.image.load(join(BASE_DIR, "images", "door", "door.png")).convert_alpha()
        self.base_surface = pygame.transform.scale(raw_img, size)

        # closed_image: fully opaque door
        self.closed_image = self.base_surface.copy()
        self.closed_image.set_alpha(self.ALPHA_OPEN)

        # initial state: locked, using closed image
        self.image     = self.closed_image
        self.rect      = self.image.get_rect(topleft=pos)
        self.is_locked = True

        # collision tracking
        self.collision_sprites = collision_sprites
        collision_sprites.add(self)
        door_group.add(self)

        # animation state
        self.animating = False
        self.anim_time = 0.0
        self.start_y   = self.rect.y

    def unlock(self):
        """Begin slide-up then fade-out animation."""
        if self.is_locked and not self.animating:
            self.is_locked  = False
            self.animating  = True
            self.anim_time  = 0.0
            self.start_y    = self.rect.y
            # remove collision immediately
            self.collision_sprites.remove(self)
            # ensure image for fade phase
            self.image = self.base_surface.copy()
            self.image.set_alpha(self.ALPHA_OPEN)

    def update(self, dt):
        if self.animating:
            self.anim_time += dt
            # slide phase
            if self.anim_time <= self.SLIDE_DURATION:
                progress = self.anim_time / self.SLIDE_DURATION
                offset = -self.rect.height * progress
                self.rect.y = self.start_y + offset
            # fade phase
            elif self.anim_time <= self.SLIDE_DURATION + self.FADE_DURATION:
                # hold at top
                self.rect.y = self.start_y - self.rect.height
                fade_t = (self.anim_time - self.SLIDE_DURATION) / self.FADE_DURATION
                alpha  = int(self.ALPHA_OPEN * (1 - fade_t))
                self.image = self.base_surface.copy()
                self.image.set_alpha(alpha)
            else:
                # done
                self.kill()
        
class SecureDoor(Door):
    """
    A door that requires a specified number of keycards to unlock,
    and uses a different "securedoor.png" sprite.
    """
    def __init__(self, pos, size, groups, collision_sprites, door_group, required_keys=2):
        super().__init__(pos, size, groups, collision_sprites, door_group)
        self.required_keys = required_keys
        # override base_surface with secure door image
        raw_img = pygame.image.load(join(BASE_DIR, "images", "door", "securedoor.png")).convert_alpha()
        self.base_surface = pygame.transform.scale(raw_img, size)
        # update closed image and current image
        self.closed_image = self.base_surface.copy()
        self.closed_image.set_alpha(self.ALPHA_OPEN)
        self.image = self.closed_image

    def unlock(self, inventory):
        # count keycards in inventory
        from __main__ import Keycard
        keycards = [itm for itm in inventory.items if isinstance(itm, Keycard)]
        if len(keycards) >= self.required_keys:
            # consume required keycards
            for _ in range(self.required_keys):
                inventory.remove(keycards.pop())
            super().unlock()
            return True
        return False