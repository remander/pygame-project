'''
Project Name: Death Star Disable
File Name: main.py
Date: 24 May 2025
Description: Main game loop and initialization. Combines all components of the game, including the player, enemies, items, and puzzles.
Members: Rohan Arni, Vinil Polepalli, Remy Mander
'''

# Import necessary modules
from settings import *
from random import randint
from pytmx.util_pygame import load_pygame
from pytmx import TiledTileLayer
from start_screen import *
import math
from random import randrange
import ast
import numpy as np
from inventory import *
from items import *
from minimap import *
from entities import *

# Initialize Pygame font module
pygame.font.init()

# Define AllSprites class to manage all game sprites, also allows for camera offset to allow for a more immersive experience
class AllSprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.Vector2()

    def draw(self, target_pos):

        self.offset.x = -(target_pos[0] - WINDOW_WIDTH / 2)
        self.offset.y = -(target_pos[1] - WINDOW_HEIGHT / 2)

        self.offset.x = min(0, max(self.offset.x, WINDOW_WIDTH - MAP_WIDTH))
        self.offset.y = min(0, max(self.offset.y, WINDOW_HEIGHT - MAP_HEIGHT))

        ground_sprites = [sprite for sprite in self if hasattr(sprite, "ground")]
        object_sprites = [sprite for sprite in self if not hasattr(sprite, "ground")]

        for layer in [ground_sprites, object_sprites]:
            for sprite in sorted(layer, key=lambda sprite: sprite.rect.centery):
                self.display_surface.blit(
                    sprite.image, sprite.rect.topleft + self.offset
                )
                if isinstance(sprite, Enemy):
                    sprite.draw_health_bar(self.display_surface, self.offset)
                    

class Game:
    def __init__(self):
        # Initialize Pygame and set up the game window
        pygame.init()
        
        # Load background music and set volume, allow for error handling if music file is missing
        music_path = join(BASE_DIR, "audio", "theme.mp3")
        try:
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.3)   # reduce background music volume to 30%
            pygame.mixer.music.play(-1)          # -1 means loop indefinitely
        except pygame.error as e:
            print(f"Could not load background music: {e}")

        # Set up the game window
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Death Star Disable")
        self.clock = pygame.time.Clock()
        self.running = True
        self.puzzle_active = False
        self.puzzle_solved   = False

        # Boss Bar time attributes
        self.time_limit = 200       # total time in seconds
        self.timer = 0             # elapsed time in seconds
        self.bar_height = 16       # height of the timer bar in pixels
        self.bar_padding = 8       # padding from top edge in pixels

        # starry background
        self.stars = [Star(WINDOW_WIDTH, WINDOW_HEIGHT) for _ in range(150)]

        # message display
        self.message = ""
        self.message_time = 0
        self.message_duration = 2000  # ms
        self.font = Tooltip.FONT

        # sprite groups
        self.all_sprites = AllSprites()
        self.collision_sprites = pygame.sprite.Group()
        self.item_sprites = pygame.sprite.Group()
        self.shootable_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()
        self.door_sprites = pygame.sprite.Group()
        self.button_sprites = pygame.sprite.Group()
        self.chest_sprites = pygame.sprite.Group()
        self.interactable_sprites = pygame.sprite.Group()
        self.puzzle_sprites = pygame.sprite.Group()
        
        # Set up shield deactivation state
        self.deactivated = False
        
        # Initialize rooms list 
        self.rooms = []  
        
        # Set up hot zone for player to escape
        self.active_escape = pygame.Rect(3000-32, 62-32, 128, 64)



        # inventory
        self.inventory = Inventory()

        # enemy spawn timer
        self.enemy_event = pygame.event.custom_type()
        pygame.time.set_timer(self.enemy_event, 300)

        # minimap


        # room shadow
        self.room_rect_world = pygame.Rect(
            64*30.5,
            64*29.5,
            18 * TILE_SIZE,
            16  * TILE_SIZE,
        )
        self.room_visible = False

        # screen flash on player hit
        self.flash_timer = 0.0
        self.flash_duration = 1.0  # seconds

        # load map and entities
        self.setup()
        
        self.minimap = Minimap(self, width=180, padding=12)
        self.map_modal_active = False

        # in-game settings button config
        self.settings_btn_radius = 24
        self.settings_btn_rect = pygame.Rect(
            WINDOW_WIDTH - self.settings_btn_radius*2 - 10,
            self.bar_padding + self.bar_height + 4,  # lower below timer bar
            self.settings_btn_radius*2,
            self.settings_btn_radius*2
        )
        self.settings_hover = False
        self.settings_modal_active = False  # ensure attribute exists to avoid errors
        # visited rooms tracking for minimap
        self.visited_rooms = set()
        # UI icon font for gear
        self.icon_font = pygame.font.Font(join(BASE_DIR, 'assets', 'VCR_OSD_MONO_1.001.ttf'), 24)

        # pre-rendered maps
        self.full_map_surface = self.generate_full_map()
        self.ground_map_surface = self.generate_ground_map()
        # track previous health for flash trigger
        self.prev_health = self.player.health  # initial health after setup

    def generate_full_map(self):
        surf = pygame.Surface((MAP_WIDTH, MAP_HEIGHT))
        # draw the ground into the full map
        for x, y, img in self.game_map.get_layer_by_name("Ground").tiles():
            surf.blit(img, (x * TILE_SIZE, y * TILE_SIZE))

        # now draw everything else (walls, objects, etc.)
        for layer in self.game_map.layers:
            if layer.name != "Ground" and hasattr(layer, "tiles"):
                for x, y, img in layer.tiles():
                    surf.blit(img, (x * TILE_SIZE, y * TILE_SIZE))

        return surf
    
    
    def switch_game(self, solution=(True, False, True, False)):
        """
        Kick off a 4‑switch puzzle. Click each square to toggle on/off.
        Press ENTER to submit. If the toggles == solution, puzzle succeeds.
        """
        # initialize puzzle state
        self.puzzle_active = True
        self.puzzle_states = [False] * 4
        self.puzzle_solution = list(solution)

        # compute on‐screen switch rectangles
        sw_size = 50
        spacing = 20
        total_w = 4 * sw_size + 3 * spacing
        start_x = (WINDOW_WIDTH - total_w) // 2
        y = (WINDOW_HEIGHT - sw_size) // 2
        self.puzzle_switch_rects = [
            pygame.Rect(start_x + i * (sw_size + spacing), y, sw_size, sw_size)
            for i in range(4)
        ]


    def generate_ground_map(self):
        """
        Generate a surface that contains only the ground layer of the map. Used for the expanded minimap.
        """
        surf = pygame.Surface((MAP_WIDTH, MAP_HEIGHT))
        for x, y, img in self.game_map.get_layer_by_name("Ground").tiles():
            surf.blit(img, (x * TILE_SIZE, y * TILE_SIZE))
        return surf

        
    def deactivate_shields(self):
        """
        Used by the Interactable object to deactivate shields.
        """
        self.deactivated = True
        self.message = "Shields deactivated!"
        self.message_time = pygame.time.get_ticks()

    def setup(self):
        # load TMX map
        game_map = load_pygame(join(BASE_DIR, "data", "game_map.tmx"))
        self.game_map = game_map
        
        for obj in game_map.get_layer_by_name("Rooms"): # Initialize rooms in the rooms list to be handled by the minimap labels
            print(obj.__dict__)
            self.rooms.append(
                {'label': f'{obj.name}', 'rect': pygame.Rect(obj.x-32, obj.y-32, obj.width, obj.height)},
            )

        # ground from TMX file
        for x, y, img in game_map.get_layer_by_name("Ground").tiles():
            Sprite((x*TILE_SIZE, y*TILE_SIZE), img, self.all_sprites)
        
        # ground elements from TMX file
        for x, y, img in game_map.get_layer_by_name("Ground Elements").tiles():
            Sprite((x*TILE_SIZE, y*TILE_SIZE), img, (self.all_sprites))

        # collisions
        for obj in game_map.get_layer_by_name("Collisions"):
            surf = pygame.Surface((obj.width, obj.height))
            surf.fill((255, 0, 0))
            CollisionSprite((obj.x-32, obj.y-32), surf, (self.collision_sprites,))
            

        # objects: doors, items, buttons, chests, interactables
        for obj in game_map.get_layer_by_name("Objects"):
            if obj.name == "Door":
                Door((obj.x-32, obj.y-32), (128,64), (self.all_sprites,),
                     self.collision_sprites, self.door_sprites)
            elif obj.name == "SecureDoor":
                req = getattr(obj, "required_keys", 2)
                SecureDoor((obj.x-32, obj.y-32), (128,64), (self.all_sprites,),
                           self.collision_sprites, self.door_sprites,
                           required_keys=req)
            elif obj.name == "Keycard":
                Keycard("Keycard", (obj.x-32, obj.y-32),
                        (self.all_sprites, self.item_sprites))
            elif obj.name == "LightButton":
                surf = pygame.image.load(join(BASE_DIR, "images", "button", "button.png")).convert_alpha()
                LightButton((obj.x-32, obj.y-32), image_surf=surf,
                            groups=(self.all_sprites, self.button_sprites),
                            game=self)
            elif obj.name == "Chest" and getattr(obj, "itemType", None) == "Keycard":
                open_image = join(BASE_DIR, "images", "chest", "chest2.png")
                closed_image = join(BASE_DIR, "images", "chest", "chest1.png")
                Chest((obj.x-32, obj.y-32),
                        (self.all_sprites, self.chest_sprites, self.collision_sprites),
                        self, "LEFT", Keycard,
                        closed_image, open_image,
                        "Keycard")
                
            
            # interactables: puzzles, buttons, etc.
            elif obj.name == "Puzzle":
                Puzzle(
                    (obj.x-32, obj.y-32),
                    size_str=getattr(obj, "itemSize", "(64,64)"),
                    init_image_url=join(BASE_DIR, "images", "interactable", "puzzle1.png"),
                    post_image_url=join(BASE_DIR, "images", "interactable", "puzzle2.png"),
                    callback=self.switch_game,
                    groups=(self.all_sprites,
                            self.interactable_sprites,
                            self.collision_sprites,
                            self.puzzle_sprites),
                    once = getattr(obj, "once", True),
                )
                
            elif obj.name == "Interactable":
                if getattr(obj, "ability", None) == "disableShield":
                    Interactable(
                        (obj.x-32, obj.y-32),
                        size_str=getattr(obj, "itemSize", "(64,64)"),
                        init_image_url=getattr(obj, "initImageUrl", ""),
                        post_image_url=getattr(obj, "postImageUrl", ""),
                        callback=self.deactivate_shields,
                        groups=(self.all_sprites,
                                self.interactable_sprites,
                                self.collision_sprites),
                        once = True,
                    )
            elif obj.name == "Blaster":
                Gun(
                    "Blaster",
                    (obj.x-32, obj.y-32),
                    (self.all_sprites, self.item_sprites),
                    self.collision_sprites,
                )

        # entities: player & enemies
        for obj in game_map.get_layer_by_name("Entities"):
            if obj.name == "Player":
                self.player = Player((obj.x, obj.y),
                                     self.all_sprites,
                                     self.collision_sprites)
            elif obj.name == "Enemy":
                frames = [pygame.image.load(
                    join(BASE_DIR, "images", "enemies", "trooper", f"{i}.png")
                ).convert_alpha() for i in range(4)]
                Enemy((obj.x, obj.y), frames,
                      (self.all_sprites, self.enemy_sprites, self.shootable_sprites),
                      self.player, self.collision_sprites)
                
            elif obj.name == "Boss":
                frames = [pygame.image.load(
                    join(BASE_DIR, "images", "enemies", "trooper", f"{i}.png")
                ).convert_alpha() for i in range(4)]
                Boss((obj.x, obj.y), frames,
                      (self.all_sprites, self.enemy_sprites, self.shootable_sprites),
                      self.player, self.collision_sprites, (self.item_sprites, self.all_sprites))
                
                


    def trigger_flash(self):
        """
        Trigger a full-screen flash effect when the player health drops below 25%.
        """
        self.flash_timer = self.flash_duration

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            
            if self.player.health <= 0:
                choice = run_game_over_screen()
                return choice

            # update boss-bar timer
            self.timer += dt
            if self.timer >= self.time_limit:
                self.choice = self.time_up()
                self.running = False

            # update flash timer
            if self.flash_timer > 0:
                self.flash_timer = max(self.flash_timer - dt, 0)

            for event in pygame.event.get():
                # allow escape using esc key
                # open in-game settings on gear button click
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.settings_btn_rect.collidepoint(event.pos):
                        run_settings_screen()
                        continue
                if self.puzzle_active:
                    # toggle switches on mouse‐click
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mx, my = event.pos
                        for i, rect in enumerate(self.puzzle_switch_rects):
                            if rect.collidepoint(mx, my):
                                self.puzzle_states[i] = not self.puzzle_states[i]

                        continue

                    # submit on ENTER
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                        if self.puzzle_states == self.puzzle_solution:
                            self.puzzle_solved   = True
                            self.puzzle_active   = False
                            self.message         = "Puzzle solved!"
                            for puzzle in self.puzzle_sprites:
                                puzzle.solve()
                                keycard_image = pygame.image.load(join(BASE_DIR, "images", "keycard", "card.png")).convert_alpha()
                                spawn_pos = (puzzle.rect.x - 64, puzzle.rect.y + 16)
                                Keycard(
                                    "Keycard",
                                    pos=spawn_pos,
                                    groups=(self.all_sprites, self.item_sprites)
                                )
                            # solve puzzle 
                            
                        else:
                            self.message         = "Wrong combination!"
                        self.message_time = pygame.time.get_ticks()
                        continue

                    # allow ESC to cancel
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.puzzle_active = False
                        continue

                
                if self.map_modal_active and event.type == pygame.MOUSEBUTTONDOWN:
                    self.map_modal_active = False
                    continue
                if event.type == pygame.QUIT:
                    self.running = False
                # -- shooting --
                active = None
                if self.inventory.items:
                    try:
                        active = self.inventory.items[self.inventory.active_slot]
                    except IndexError:
                        active = None
                    if hasattr(active, 'input'):
                        active.input(event,
                                     self.player.rect.center,
                                     self.all_sprites.offset,
                                     (self.shootable_sprites, self.all_sprites))
                # world click for buttons, doors, chests, minimap
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Compute camera offset and world position
                    mx,my = event.pos
                    ox,oy = self.all_sprites.offset
                    wp = (mx-ox, my-oy)
                    px,py = self.player.rect.center
                    # buttons
                    for btn in self.button_sprites:
                        if btn.rect.collidepoint(wp):
                            if abs(btn.rect.centerx-px)<100 and abs(btn.rect.centery-py)<100:
                                btn.press(); break
                            else:
                                self.message = "Come close to the button to press it"
                                self.message_time = pygame.time.get_ticks(); break
                    # doors & interactables
                    for grp in (self.interactable_sprites, self.door_sprites, self.chest_sprites):
                        for obj in grp:
                            if obj.rect.collidepoint(wp):
                                dist = abs(obj.rect.centerx-px)<100 and abs(obj.rect.centery-py)<100
                                if isinstance(obj, SecureDoor):
                                    if not obj.unlock(self.inventory):
                                        self.message = f"Need {obj.required_keys} keycards to unlock"
                                        self.message_time = pygame.time.get_ticks()
                                elif isinstance(obj, Door):
                                    obj.unlock()
                                elif hasattr(obj, 'open'):
                                    if not obj.is_open:
                                        if dist:
                                            obj.open()
                                        else:
                                            self.message = "Come close to the chest to open it"
                                            self.message_time = pygame.time.get_ticks()
                                else:
                                    obj.click()
                                break
                    # minimap modal
                    if self.minimap.rect.collidepoint(event.pos):
                        self.map_modal_active = True
                        continue

            # collisions & pickups
            hits = pygame.sprite.spritecollide(
                self.player, self.item_sprites, False,
                collided=lambda p,i: p.hitbox_rect.colliderect(i.rect)
            )
            for itm in hits:
                if self.inventory.add(itm):
                    itm.kill(); self.item_sprites.remove(itm)

            # update & draw
            self.all_sprites.update(dt)
            for star in self.stars:
                star.update(dt)
            # track visited rooms
            for room in self.rooms:
                if room['rect'].collidepoint(self.player.rect.center):
                    self.visited_rooms.add(room['label'])
            # detect health drop and trigger flash only when below 25% health
            if self.player.health < self.prev_health and self.player.health / self.player.max_health < 0.25:
                self.trigger_flash()
            self.prev_health = self.player.health

            self.display_surface.fill("black")
            for star in self.stars:
                star.draw(self.display_surface)

            # camera offset
            tx,ty = self.player.rect.center
            off = self.all_sprites.offset
            off.x = min(0, max(-(tx-WINDOW_WIDTH/2), WINDOW_WIDTH-MAP_WIDTH))
            off.y = min(0, max(-(ty-WINDOW_HEIGHT/2), WINDOW_HEIGHT-MAP_HEIGHT))

            # draw layers: ground, items, buttons, doors, others
            ground = [s for s in self.all_sprites if hasattr(s,'ground')]
            for s in sorted(ground, key=lambda s: s.rect.centery):
                self.display_surface.blit(s.image, s.rect.topleft+off)
            for itm in sorted(self.item_sprites, key=lambda s: s.rect.centery):
                self.display_surface.blit(itm.image, itm.rect.topleft+off)
                if itm.rect.collidepoint(pygame.mouse.get_pos()):
                    itm.tooltip.draw(self.display_surface)
            non_ground = [s for s in self.all_sprites if not hasattr(s,'ground') and s not in self.item_sprites]
            buttons    = [s for s in non_ground if isinstance(s, LightButton)]
            doors      = [s for s in non_ground if isinstance(s, Door)]
            others     = [s for s in non_ground if s not in buttons+doors]
            for layer in (buttons, doors, others):
                for s in sorted(layer, key=lambda s: s.rect.centery):
                    self.display_surface.blit(s.image, s.rect.topleft+off)
                    if isinstance(s, Enemy):
                        s.draw_health_bar(self.display_surface, off)

            # room shadow
            if not self.room_visible:
                rs = self.room_rect_world.copy()
                rs.topleft = (rs.x+off.x, rs.y+off.y)
                pygame.draw.rect(self.display_surface, (0,0,0,0), rs)

            # draw full-screen flash overlay before UI
            if self.flash_timer > 0 and self.player.health / self.player.max_health < 0.25:
                alpha = int(200 * (self.flash_timer / self.flash_duration))
                flash_surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                flash_surf.fill((255, 0, 0, alpha))
                self.display_surface.blit(flash_surf, (0, 0))
            
            # inventory, minimap, messages
            cols   = self.inventory.SLOTS_PER_ROW
            slot   = self.inventory.SLOT_SIZE
            inv_w  = cols * slot
            rows   = math.ceil(self.inventory.max_slots / cols)
            inv_h  = rows * slot

            # health bar dimensions
            bar_w  = inv_w
            bar_h  = 12
            pad    = 5

            # position: align left with inventory (10px margin), 
            # sit pad px above inventory bg (which has a 10px bottom margin)
            x = 10
            y = WINDOW_HEIGHT - inv_h - 10 - pad - bar_h

            # draw background
            pygame.draw.rect(
                self.display_surface,
                (60, 60, 60),
                (x, y, bar_w, bar_h)
            )
            # draw foreground
            fg_w = int(bar_w * (self.player.health / self.player.max_health))
            pygame.draw.rect(
                self.display_surface,
                (0, 200, 0),
                (x, y, fg_w, bar_h)
            )


            
            self.inventory.update(self.display_surface, dt)
            self.minimap.draw(self.display_surface)
            # settings button icon
            gear_text = self.icon_font.render('⌖', True, (200,200,200))  # gear-like icon
            gx, gy = self.settings_btn_rect.topleft
            # change color on hover
            if self.settings_btn_rect.collidepoint(pygame.mouse.get_pos()):
                gear_text = self.icon_font.render('⌖', True, (255,255,255))
            self.display_surface.blit(gear_text, (gx+4, gy+4))
            # inventory, minimap, messages


            # draw boss‐bar timer on top
            full_rect = pygame.Rect(
                self.bar_padding, self.bar_padding,
                WINDOW_WIDTH - 2 * self.bar_padding, self.bar_height
            )
            pygame.draw.rect(self.display_surface, (100, 100, 100), full_rect)  # grey background

            pct = max(0, (self.time_limit - self.timer) / self.time_limit)
            active_w = int((WINDOW_WIDTH - 2 * self.bar_padding) * pct)
            active_rect = pygame.Rect(
                self.bar_padding, self.bar_padding, active_w, self.bar_height
            )

            pygame.draw.rect(self.display_surface, (0, 120, 255), active_rect)  # blue foreground
            
            
            tx, ty = self.player.rect.center
            off = self.all_sprites.offset
            off.x = min(0, max(-(tx - WINDOW_WIDTH / 2), WINDOW_WIDTH - MAP_WIDTH))
            off.y = min(0, max(-(ty - WINDOW_HEIGHT / 2), WINDOW_HEIGHT - MAP_HEIGHT))

            # --- WIN CONDITION CHECK INSERTED HERE ---
            # if shields are down and player reaches escape zone:
            if self.deactivated and self.active_escape.collidepoint(self.player.rect.center):
                print("YOU WIN!")
                choice = run_you_win_screen()
                return choice


            

            # map modal
            if self.map_modal_active:
                modal_bg = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                modal_bg.fill((0, 0, 0, 200))
                self.display_surface.blit(modal_bg, (0, 0))
                # scale full map to fit screen
                scale = min(WINDOW_WIDTH/MAP_WIDTH, WINDOW_HEIGHT/MAP_HEIGHT) * 0.9
                mw = int(MAP_WIDTH * scale)
                mh = int(MAP_HEIGHT * scale)
                scaled_map = pygame.transform.scale(self.full_map_surface, (mw, mh))
                mx = (WINDOW_WIDTH - mw) // 2
                my = (WINDOW_HEIGHT - mh) // 2
                self.display_surface.blit(scaled_map, (mx, my))
                # draw player position on modal map
                px = int(self.player.rect.centerx / MAP_WIDTH * mw) + mx
                py = int(self.player.rect.centery / MAP_HEIGHT * mh) + my
                pygame.draw.circle(self.display_surface, (0, 255, 0), (px, py), max(4, int(4 * scale)))
                # draw enemies on modal map
                for e in self.enemy_sprites:
                    ex = int(e.rect.centerx / MAP_WIDTH * mw) + mx
                    ey = int(e.rect.centery / MAP_HEIGHT * mh) + my
                    pygame.draw.circle(self.display_surface, (255, 0, 0), (ex, ey), max(2, int(2 * scale)))
                # draw items (including guns) on modal map
                for itm in self.item_sprites:
                    ix = int(itm.rect.centerx / MAP_WIDTH * mw) + mx
                    iy = int(itm.rect.centery / MAP_HEIGHT * mh) + my
                    # yellow dot for items
                    pygame.draw.circle(self.display_surface, (255, 215, 0), (ix, iy), max(3, int(3 * scale)))
                # border around modal map
                pygame.draw.rect(self.display_surface, (255,255,255), pygame.Rect(mx, my, mw, mh), 2)
                # draw unique room labels with smaller font
                label_font = pygame.font.Font(join(BASE_DIR, 'assets', 'VCR_OSD_MONO_1.001.ttf'), 14)
                drawn = set()
                for rm in self.rooms:
                    label = rm['label']
                    if label in drawn:
                        continue
                    drawn.add(label)
                    r = rm['rect']
                    rx_s = mx + int(r.x / MAP_WIDTH * mw)
                    ry_s = my + int(r.y / MAP_HEIGHT * mh)
                    rw_s = int(r.width / MAP_WIDTH * mw)
                    rh_s = int(r.height / MAP_HEIGHT * mh)
                    center = (rx_s + rw_s//2, ry_s + rh_s//2)
                    txt_s = label_font.render(label, True, (255,255,255))
                    tr = txt_s.get_rect(center=center)
                    self.display_surface.blit(txt_s, tr)
                    # tooltip on hover over room label
                    if tr.collidepoint(pygame.mouse.get_pos()):
                        desc = rm.get('desc', label)
                        tip_s = label_font.render(desc, True, (255,215,0))
                        tip_bg = pygame.Surface((tip_s.get_width()+4, tip_s.get_height()+4))
                        tip_bg.fill((0,0,0))
                        px, py = pygame.mouse.get_pos()
                        self.display_surface.blit(tip_bg, (px+10, py+10))
                        self.display_surface.blit(tip_s, (px+12, py+12))
                
                
            if self.puzzle_active:
                # draw the 4 switches
                
                modal_bg = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                modal_bg.fill((0, 0, 0, 200))
                self.display_surface.blit(modal_bg, (0, 0))
                # scale full map to fit screen
                
                for i, rect in enumerate(self.puzzle_switch_rects):
                    color = (0, 255, 0) if self.puzzle_states[i] else (255, 0, 0)
                    pygame.draw.rect(self.display_surface, color, rect)
                    # draw text inside switch
                    text = self.font.render(str(i+1), True, (0, 0, 0))
                    text_rect = text.get_rect(center=rect.center)
                    self.display_surface.blit(text, text_rect)

            # Display message if set
            if pygame.time.get_ticks()-self.message_time < self.message_duration:
                shadow = self.font.render(self.message, True, (0,0,0))
                rect_s = shadow.get_rect(center=(WINDOW_WIDTH/2,50)); rect_s.y+=2
                self.display_surface.blit(shadow, rect_s)
                main   = self.font.render(self.message, True, (255,0,0))
                rect_m = main.get_rect(center=(WINDOW_WIDTH/2,50))
                self.display_surface.blit(main, rect_m)

            pygame.display.update()
            

        
        return self.choice if hasattr(self, 'choice') else None

    def time_up(self):
        print("Time's up! Exiting.")
        choice = run_game_over_screen()
        return choice


if __name__ == "__main__":
    while True:
        print("Starting game loop...")
        selection = run_start_screen()

        if selection == "play":
            game = Game()
            choice = game.run()

            if choice == "retry":
                print("Retrying game...")
                continue
            else:  # "quit" or None
                pygame.quit()
                sys.exit()

        elif selection == "instructions":
            # implement instructions...
            pass

        elif selection == "settings":
            # implement settings...
            pass


