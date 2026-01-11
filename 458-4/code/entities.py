'''
Project Name: Death Star Disable
File Name: entities.py
Date: 24 May 2025
Description: Defines the entity, player, and boss classes for the game.
'''


from settings import *
import items

# Enemy class (extends pygame.sprite.Sprite)
class Enemy(pygame.sprite.Sprite): 
    def __init__(self, pos, frames, groups, player, collision_sprites, interaction_radius=400):
        super().__init__(groups)
        self.player = player
        self.interaction_radius = interaction_radius

        # ---- animation setup ----
        # frames: [0.png, 1.png, 2.png, 3.png]
        self.frames = frames
        self.frame_index = 0
        self.animation_speed = 6  # frames per second
        self.state = 'idle'
        self.image = self.frames[0]

        # rect & hitbox
        self.rect = self.image.get_rect(center=pos)
        self.hitbox_rect = self.rect.inflate(-20, -40)
        self.collision_sprites = collision_sprites

        # movement
        self.direction = pygame.Vector2()
        self.speed = 300  # pixels per second

        # health
        self.max_health = 200
        self.health = self.max_health

        # death timer
        self.death_time = 0
        self.death_duration = 400  # ms

        # engagement & shooting
        self.engage_radius = 200       # stop this far from the player
        self.shoot_cooldown = 1.5      # seconds between shots
        self.time_since_last_shot = 0.0

        # for bullet rendering
        self.render_group = groups[0]

    # Set the state of the enemy and reset the frame index
    def set_state(self, new_state):
        if new_state != self.state:
            self.state = new_state
            self.frame_index = 0

    def animate_movement(self, dt):
        # only cycle through frames 0,1,2
        self.frame_index += self.animation_speed * dt
        idx = int(self.frame_index) % 3
        self.image = self.frames[idx]

    def shoot(self):
        # create a bullet from the enemy to the player
        origin    = pygame.Vector2(self.rect.center)
        direction = pygame.Vector2(self.player.rect.center) - origin
        items.Bullet(origin, direction,
               (pygame.sprite.Group(self.player), self.render_group), collision_sprites=self.collision_sprites,
               damage=5)
        # show shooting frame
        self.set_state('shooting')
        self.image = self.frames[3]

    def move(self, dt):
        # calculate direction towards player
        to_player = pygame.Vector2(self.player.rect.center) - pygame.Vector2(self.hitbox_rect.center)
        if to_player.length_squared() > 0:
            self.direction = to_player.normalize()
        else:
            self.direction = pygame.Vector2()

        dx = self.direction.x * self.speed * dt
        dy = self.direction.y * self.speed * dt

        # horizontal collision (ensure no wall collisions)
        self.hitbox_rect.x += dx 
        for sprite in self.collision_sprites:
            if self.hitbox_rect.colliderect(sprite.rect):
                if dx > 0:
                    self.hitbox_rect.right = sprite.rect.left
                elif dx < 0:
                    self.hitbox_rect.left = sprite.rect.right
                self.direction.x = 0
                break

        # vertical collision (ensure no ceiling/floor collisions)
        self.hitbox_rect.y += dy
        for sprite in self.collision_sprites:
            if self.hitbox_rect.colliderect(sprite.rect):
                if dy > 0:
                    self.hitbox_rect.bottom = sprite.rect.top
                elif dy < 0:
                    self.hitbox_rect.top = sprite.rect.bottom
                self.direction.y = 0
                break

        self.rect.center = self.hitbox_rect.center

    # Destroy the enemy, setting the death time and changing the image
    def destroy(self):
        self.death_time = pygame.time.get_ticks()
        surf = pygame.mask.from_surface(self.frames[0]).to_surface()
        surf.set_colorkey("black")
        self.image = surf

    # Helper function to handle the death timer
    def death_timer(self):
        if pygame.time.get_ticks() - self.death_time >= self.death_duration:
            self.kill()

    # Animate the enemy's health bar
    def draw_health_bar(self, surface, offset):
        bar_w = self.rect.width
        bar_h = 5
        ratio = self.health / self.max_health
        bg = pygame.Rect(self.rect.left + offset.x,
                         self.rect.top - 10 + offset.y,
                         bar_w, bar_h)
        fg = pygame.Rect(self.rect.left + offset.x,
                         self.rect.top - 10 + offset.y,
                         bar_w * ratio, bar_h)
        pygame.draw.rect(surface, (60, 60, 60), bg)
        pygame.draw.rect(surface, (255, 0, 0), fg)

    # Update the enemy's state and handle movement, shooting, and death
    def update(self, dt):
        # if dead, run death timer only
        if self.death_time:
            self.death_timer()
            return

        # advance shot timer
        self.time_since_last_shot += dt

        # distance to player
        to_player = pygame.Vector2(self.player.rect.center) - pygame.Vector2(self.rect.center)
        dist = to_player.length()

        # pick state
        if dist > self.interaction_radius:
            self.set_state('idle')
        elif dist > self.engage_radius:
            self.set_state('moving')
        else:
            # in shoot‐range
            if self.time_since_last_shot >= self.shoot_cooldown:
                self.time_since_last_shot = 0.0
                self.shoot()
            else:
                # near and waiting
                self.set_state('idle')

        # execute per state
        if self.state == 'moving':
            self.move(dt)
            self.animate_movement(dt)

        elif self.state == 'shooting':
            # we already set the shoot frame; next tick go idle
            self.set_state('idle')

        else:  # idle
            # far‐idle: frame 0; near‐idle: frame 3
            if dist <= self.interaction_radius:
                self.image = self.frames[3]
            else:
                self.image = self.frames[0]


# Player class (extends pygame.sprite.Sprite)
class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites):
        super().__init__(groups)
        self.image = pygame.image.load(
            join(BASE_DIR, "images", "player", "down", "0.png")
        ).convert_alpha()
        self.load_images()
        self.state, self.frame_index = "down", 0
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-60, -90)

        self.direction = pygame.math.Vector2(1, 0)
        self.speed = 450
        self.collision_sprites = collision_sprites
        
        # ——— NEW health attributes ———
        self.max_health = 100
        self.health     = self.max_health
        # walking sound effect setup
        self.walk_sound = pygame.mixer.Sound(join(BASE_DIR, 'audio', 'Footstep.ogg'))
        self.walk_sound.set_volume(SFX_VOLUME)
        self.step_interval = 0.2  # seconds between steps, faster footstep sounds
        self.step_timer = 0.0

    # Load all player images from the "images/player" directory for walking animations
    def load_images(self):
        self.frames = {"left": [], "right": [], "up": [], "down": []}
        for state in self.frames.keys():
            for folder_path, sub_folders, file_names in walk(
                join(BASE_DIR, "images", "player", state)
            ):
                if file_names:
                    for file_name in sorted(
                        [
                            f
                            for f in file_names
                            if f.endswith(".png") and f.split(".")[0].isdigit()
                        ],
                        key=lambda name: int(name.split(".")[0]),
                    ):
                        full_path = join(folder_path, file_name)
                        surf = pygame.image.load(full_path).convert_alpha()
                        self.frames[state].append(surf)

    # Input handling for player movement
    def input(self):
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
        self.direction.y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        self.direction = (
            self.direction.normalize()
            if self.direction.magnitude() > 0
            else self.direction
        )

    # Move the player based on input and handle collisions (euler integration)
    def move(self, dt):
        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.collision("horizontal")
        self.hitbox_rect.y += self.direction.y * self.speed * dt
        self.collision("vertical")

        # lock hitbox from leaving boundary
        if self.hitbox_rect.left < 0:
            self.hitbox_rect.left = 0
        if self.hitbox_rect.right > MAP_WIDTH:
            self.hitbox_rect.right = MAP_WIDTH
        if self.hitbox_rect.top < 0:
            self.hitbox_rect.top = 0
        if self.hitbox_rect.bottom > MAP_HEIGHT:
            self.hitbox_rect.bottom = MAP_HEIGHT

        # sync the display rect
        self.rect.center = self.hitbox_rect.center

    # Handle collisions with other sprites 
    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if direction == "horizontal":
                    if self.direction.x > 0:
                        self.hitbox_rect.right = sprite.rect.left
                    if self.direction.x < 0:
                        self.hitbox_rect.left = sprite.rect.right
                else:
                    if self.direction.y < 0:
                        self.hitbox_rect.top = sprite.rect.bottom
                    if self.direction.y > 0:
                        self.hitbox_rect.bottom = sprite.rect.top
        
    # Animate the player based on movement direction
    def animate(self, dt):

        if self.direction.x != 0:
            self.state = "right" if self.direction.x > 0 else "left"
        if self.direction.y != 0:
            self.state = "down" if self.direction.y > 0 else "up"

        self.frame_index = (
            self.frame_index + (10 * dt) if self.direction.magnitude() != 0 else 0
        )
        self.image = self.frames[self.state][
            int(self.frame_index) % len(self.frames[self.state])
        ]

    # Update the player state, handle input, movement, animation, and sound effects
    def update(self, dt):
        self.input()
        self.move(dt)
        self.animate(dt)
        # play walking sfx when moving
        if self.direction.magnitude() > 0:
            self.step_timer -= dt
            if self.step_timer <= 0:
                self.walk_sound.play()
                self.step_timer = self.step_interval
        else:
            self.step_timer = 0.0

# Boss class (extends Enemy)
class Boss(Enemy):
    def __init__(self, pos, frames, groups, player, collision_sprites, drop_groups, interaction_radius=900):
        # First invert each frame’s colors
        inverted_frames = [self._invert_surface(f) for f in frames]
        # Initialize as a normal Enemy with inverted frames
        super().__init__(pos, inverted_frames, groups, player, collision_sprites, interaction_radius)

        # Triple health
        self.max_health *= 3
        self.health = self.max_health

        # Increase per‐shot damage multiplier
        self.damage_multiplier = 1.5
        self.drop_groups = drop_groups

    # Invert the colors of a surface, preserving alpha transparency for a boss effect
    def _invert_surface(self, surf: pygame.Surface) -> pygame.Surface:
        """Return a new Surface with all RGB channels inverted, preserving alpha."""
        inv = pygame.Surface(surf.get_size(), flags=pygame.SRCALPHA)
        # copy RGB and invert
        arr = pygame.surfarray.pixels3d(surf)
        inv_arr = pygame.surfarray.pixels3d(inv)
        inv_arr[:] = 255 - arr
        # copy alpha
        alpha = pygame.surfarray.pixels_alpha(surf)
        pygame.surfarray.pixels_alpha(inv)[:] = alpha
        # cleanup locks
        del arr, inv_arr, alpha
        return inv

    # Override the shoot method to apply a damage multiplier
    def shoot(self):
        origin    = pygame.Vector2(self.rect.center)
        direction = pygame.Vector2(self.player.rect.center) - origin
        # apply the damage multiplier
        damage = int(20 * self.damage_multiplier)
        items.Bullet(
            origin, direction,
            (pygame.sprite.Group(self.player), self.render_group),
            collision_sprites=self.collision_sprites,
            damage=damage
        )
        # show shooting frame
        self.set_state('shooting')
        self.image = self.frames[3]

    # Override the kill method to drop a keycard
    def kill(self):
        spawn_pos = (self.rect.x, self.rect.y)
        Keycard = items.Keycard(
            "Keycard",
        
            self.rect.center,
            self.drop_groups
        )
        super().kill()
