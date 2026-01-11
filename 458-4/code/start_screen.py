'''
Project Name: Death Star Disable
File Name: start_screen.py
Date: 24 May 2025
Description: Defines the start screen for the game, including a pixelated button style, starfield background, and options to play, view instructions, or change settings.
'''

import pygame
import sys
import os
import random
import math
import settings
from settings import *

# Constants for the start screen
WIDTH = WINDOW_WIDTH
HEIGHT = WINDOW_HEIGHT

# Ensure the assets directory exists
class Button:
    def __init__(self, x, y, width, height, text, font):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.is_hovered = False
        self.pixel_border = []
        
        # Create pixelated border effect
        self.generate_pixel_border()
        
    def generate_pixel_border(self):
        # Create pixelated edge for Star Wars retro feel
        self.pixel_border = []
        rect = self.rect.inflate(4, 4)
        pixel_size = 2
        
        # Top and bottom pixelated edges
        for x in range(rect.left, rect.right, pixel_size):
            self.pixel_border.append((x, rect.top, pixel_size, pixel_size))
            self.pixel_border.append((x, rect.bottom - pixel_size, pixel_size, pixel_size))
            
        # Left and right pixelated edges
        for y in range(rect.top, rect.bottom, pixel_size):
            self.pixel_border.append((rect.left, y, pixel_size, pixel_size))
            self.pixel_border.append((rect.right - pixel_size, y, pixel_size, pixel_size))
        
    def draw(self, surface):
        # Star Wars style pixelated button
        color = (255, 232, 31)  # Star Wars yellow
        border_color = (255, 255, 255) if self.is_hovered else (137, 123, 7)  # White when hovered, darker yellow normally
        
        # Draw button with pixelated style
        pygame.draw.rect(surface, color, self.rect, 0, border_radius=2)
        
        # Draw pixelated border
        for pixel in self.pixel_border:
            pygame.draw.rect(surface, border_color, pixel)
        
        # Render text with slight shadow for that retro look
        shadow_surf = self.font.render(self.text, True, (0, 0, 0))
        shadow_rect = shadow_surf.get_rect(center=(self.rect.centerx + 2, self.rect.centery + 2))
        surface.blit(shadow_surf, shadow_rect)
        
        text_surf = self.font.render(self.text, True, (0, 0, 0))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered
    
    def is_clicked(self, mouse_pos, mouse_clicked):
        return self.is_hovered and mouse_clicked

# Ensure the assets directory exists
class Star:
    def __init__(self):
        self.reset(True)
        
    def reset(self, initial=False):
        # Stars start at random positions
        if initial:
            self.y = random.randint(0, HEIGHT)
        else:
            self.y = 0
        self.x = random.randint(0, WIDTH)
        self.speed = random.uniform(0.5, 3.0)
        self.size = max(1, self.speed / 1.5)  # Faster stars appear bigger (closer)
        self.brightness = random.randint(180, 255)  # Vary star brightness
        
    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.reset()
            
    def draw(self, surface):
        color = (self.brightness, self.brightness, self.brightness)
        if self.size <= 1:
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(self.size))
        else:
            # For larger stars, make them pixelated
            size = int(self.size)
            pygame.draw.rect(surface, color, (int(self.x) - size//2, int(self.y) - size//2, size, size))

# Run the start screen
def run_start_screen():
    pygame.init()
    
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Death Star Disable")
    
    clock = pygame.time.Clock()
    FPS = 60
    
    # Load font
    font_path = os.path.join("assets", "VCR_OSD_MONO_1.001.ttf")
    main_font = pygame.font.Font(font_path, 72)
    button_font = pygame.font.Font(font_path, 36)
    small_button_font = pygame.font.Font(font_path, 28)  # Smaller font for instructions and settings
    
    # Create improved starfield background with different speeds
    stars = [Star() for _ in range(300)]
    
    # Create buttons
    btn_width, btn_height = 200, 60
    play_btn = Button(WIDTH//2 - btn_width//2, HEIGHT//2, btn_width, btn_height, "PLAY", button_font)
    
    # Place instructions and settings buttons side by side with smaller text
    instructions_btn = Button(WIDTH//2 - btn_width - 20, HEIGHT//2 + btn_height + 70, btn_width, btn_height, "INSTRUCTIONS", small_button_font)
    settings_btn = Button(WIDTH//2 + 20, HEIGHT//2 + btn_height + 70, btn_width, btn_height, "SETTINGS", small_button_font)
    
    # For title crawl effect
    title_y = HEIGHT//4
    title_target_y = HEIGHT//4
    
    running = True
    selection = None
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        mouse_clicked = False
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    mouse_clicked = True
        
        # Check button hover and clicks
        play_btn.check_hover(mouse_pos)
        instructions_btn.check_hover(mouse_pos)
        settings_btn.check_hover(mouse_pos)
        
        if play_btn.is_clicked(mouse_pos, mouse_clicked):
            selection = "play"
            running = False
        elif instructions_btn.is_clicked(mouse_pos, mouse_clicked):
            run_instructions_screen()
        elif settings_btn.is_clicked(mouse_pos, mouse_clicked):
            run_settings_screen()
        
        # Draw everything
        # Star Wars style black background
        screen.fill((0, 0, 0))
        
        # Draw and update stars
        for star in stars:
            star.update()
            star.draw(screen)
        
        # Smooth out title position
        title_y = title_y * 0.9 + title_target_y * 0.1
        
        # Title text with Star Wars yellow
        title_surf = main_font.render("DEATH STAR DISABLE", True, (255, 232, 31))
        title_rect = title_surf.get_rect(center=(WIDTH//2, title_y))
        
        # Draw title with shadow for that Star Wars effect
        shadow_surf = main_font.render("DEATH STAR DISABLE", True, (100, 90, 10))
        shadow_rect = shadow_surf.get_rect(center=(WIDTH//2 + 4, title_y + 4))
        screen.blit(shadow_surf, shadow_rect)
        screen.blit(title_surf, title_rect)
        
        # Draw subtitle with enhanced styling
        subtitle_font = pygame.font.Font(font_path, 24)
        subtitle_surf = subtitle_font.render("A long time ago in a galaxy far, far away...", True, (255, 232, 31))
        subtitle_rect = subtitle_surf.get_rect(center=(WIDTH//2, title_y + 80))
        
        # Add pixelated effect to subtitle
        subtitle_shadow = subtitle_font.render("A long time ago in a galaxy far, far away...", True, (100, 90, 10))
        subtitle_shadow_rect = subtitle_shadow.get_rect(center=(WIDTH//2 + 2, title_y + 82))
        screen.blit(subtitle_shadow, subtitle_shadow_rect)
        screen.blit(subtitle_surf, subtitle_rect)
        
        # Draw buttons
        play_btn.draw(screen)
        instructions_btn.draw(screen)
        settings_btn.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    return selection

# Function to run the instructions screen
def run_instructions_screen():
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    font_path = os.path.join("assets", "VCR_OSD_MONO_1.001.ttf")
    title_font = pygame.font.Font(font_path, 48)
    text_font = pygame.font.Font(font_path, 28)
    back_btn = Button(50, HEIGHT - 80, 120, 50, "BACK", text_font)
    instructions = [
        "Move: W A S D",
        "Interact / Confirm: Left-click",
        "Fire Blaster: Space",
        "Use Keycard on Door: Left-click",
        "Cycle Active Inventory Slot: → / ← arrows",
        "Direct-select Inventory Slot: 1…8",
        "To enter certain rooms, you need 2 keycards",
    ]
    running = True
    while running:
        clicked = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = True
        back_btn.check_hover(pygame.mouse.get_pos())
        if back_btn.is_clicked(pygame.mouse.get_pos(), clicked):
            break
        screen.fill((0,0,0))
        # title
        title_surf = title_font.render("CONTROLS", True, (255,232,31))
        screen.blit(title_surf, title_surf.get_rect(center=(WIDTH//2, 80)))
        # list instructions
        for i, line in enumerate(instructions):
            surf = text_font.render(line, True, (200,200,200))
            screen.blit(surf, (100, 150 + i*40))
        back_btn.draw(screen)
        pygame.display.flip()
        clock.tick(60)

# Function to run the instructions screen
def run_settings_screen():
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    font_path = os.path.join("assets", "VCR_OSD_MONO_1.001.ttf")
    title_font = pygame.font.Font(font_path, 48)
    text_font = pygame.font.Font(font_path, 28)
    # layout parameters
    slider_length = WIDTH - 300
    back_btn = Button(50, HEIGHT - 80, 120, 50, "BACK", text_font)
    # define audio sliders
    audio_values = {"Music": settings.MUSIC_VOLUME, "SFX": settings.SFX_VOLUME}
    # control scheme toggle button
    y_base = 150
    # enlarge controls toggle button to fit text
    ctrl_width = 280
    ctrl_btn = Button(WIDTH//2 - ctrl_width//2, y_base + len(audio_values)*80 + 50, ctrl_width, 40, f"Controls: {settings.CONTROL_SCHEME}", text_font)
    active_slider = None
    stars = [Star() for _ in range(200)]
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                # back button click
                if back_btn.is_clicked((mx, my), True):
                    running = False; break
                # control toggle click
                if ctrl_btn.is_clicked((mx, my), True):
                    settings.CONTROL_SCHEME = "ARROWS" if settings.CONTROL_SCHEME == "WASD" else "WASD"
                    ctrl_btn.text = f"Controls: {settings.CONTROL_SCHEME}"
                    break
                # audio slider drag start
                y_base = 150
                for i, (label, val) in enumerate(audio_values.items()):
                    y = y_base + i * 80
                    x0, x1 = 200, 200 + slider_length
                    handle_x = x0 + int(val * slider_length)
                    if abs(mx - handle_x) <= 12 and abs(my - y) <= 12:
                        active_slider = label
                        break
            elif event.type == pygame.MOUSEMOTION and active_slider is not None and event.buttons[0]:
                mx, my = event.pos
                label = active_slider
                idx = list(audio_values.keys()).index(label)
                y = 150 + idx * 80
                x0, x1 = 200, 200 + slider_length
                frac = max(0, min(1, (mx - x0) / (x1 - x0)))
                if label == 'Music':
                    settings.MUSIC_VOLUME = frac; pygame.mixer.music.set_volume(frac)
                else:
                    settings.SFX_VOLUME = frac
                audio_values[label] = frac
            elif event.type == pygame.MOUSEBUTTONUP:
                active_slider = None
        # draw starfield background
        screen.fill((0,0,0))
        for star in stars:
            star.update(); star.draw(screen)
        # title
        title = title_font.render("SETTINGS", True, (255,232,31))
        screen.blit(title, (50, 50))
        # draw audio sliders
        y_base = 150
        for i, (label, val) in enumerate(audio_values.items()):
            label_surf = text_font.render(label, True, (200,200,200))
            y = y_base + i * 80
            screen.blit(label_surf, (100, y - 20))
            pygame.draw.line(screen, (100,100,100), (200, y), (200+slider_length, y), 4)
            handle_x = 200 + int(val * slider_length)
            pygame.draw.circle(screen, (255,232,31), (handle_x, y), 12)
        # draw control toggle
        ctrl_btn.check_hover(pygame.mouse.get_pos()); ctrl_btn.draw(screen)
        # back button over starfield
        back_btn.check_hover(pygame.mouse.get_pos()); back_btn.draw(screen)
        pygame.display.flip()
        clock.tick(60)

# Function to run the game over screen
def run_game_over_screen():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Game Over")
    clock = pygame.time.Clock()

    # Fonts
    font_path = os.path.join("assets", "VCR_OSD_MONO_1.001.ttf")
    title_font = pygame.font.Font(font_path, 72)
    btn_font = pygame.font.Font(font_path, 36)

    # Stars
    stars = [Star() for _ in range(300)]

    # Buttons
    btn_w, btn_h = 200, 60
    retry_btn = Button(WIDTH//2-btn_w-20, HEIGHT//2+60, btn_w, btn_h, "RETRY", btn_font)
    quit_btn = Button(WIDTH//2+20, HEIGHT//2+60, btn_w, btn_h, "QUIT", btn_font)

    title_y = HEIGHT//3
    running = True
    choice = None
    while running:
        mouse = pygame.mouse.get_pos()
        clicked = False
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1: clicked = True

        for b in (retry_btn, quit_btn): b.check_hover(mouse)
        if retry_btn.is_clicked(mouse, clicked): 
            print("Retry button clicked")
            choice = 'retry'
            running = False
        if quit_btn.is_clicked(mouse, clicked): choice = 'quit'; running = False

        screen.fill((0,0,0))
        for s in stars: s.update(); s.draw(screen)

        # Game Over title
        shadow = title_font.render("GAME OVER", True, (100,0,0))
        screen.blit(shadow, shadow.get_rect(center=(WIDTH//2+4, title_y+4)))
        title = title_font.render("GAME OVER", True, (255,50,50))
        screen.blit(title, title.get_rect(center=(WIDTH//2, title_y)))

        for b in (retry_btn, quit_btn): b.draw(screen)
        pygame.display.flip()
        clock.tick(60)
        
    return choice


def run_you_win_screen():
    """
    Displays a "You Win" screen with a starfield background and options to play again or quit.
    Returns:
        str: 'play_again' if the player chooses to replay, 'quit' to exit the game.
    """
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("You Win!")
    clock = pygame.time.Clock()

    # Load fonts
    font_path = os.path.join("assets", "VCR_OSD_MONO_1.001.ttf")
    title_font = pygame.font.Font(font_path, 72)
    btn_font = pygame.font.Font(font_path, 36)

    # Create starfield
    stars = [Star() for _ in range(300)]

    # Create buttons
    btn_w, btn_h = 200, 60
    play_again_btn = Button(WIDTH//2 - btn_w - 20, HEIGHT//2 + 60, btn_w, btn_h, "AGAIN", btn_font)
    quit_btn = Button(WIDTH//2 + 20, HEIGHT//2 + 60, btn_w, btn_h, "QUIT", btn_font)

    title_y = HEIGHT // 3
    running = True
    choice = None

    while running:
        mouse_pos = pygame.mouse.get_pos()
        clicked = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = True

        # Update hover state
        for btn in (play_again_btn, quit_btn):
            btn.check_hover(mouse_pos)

        # Check clicks
        if play_again_btn.is_clicked(mouse_pos, clicked):
            choice = 'retry'
            running = False
        if quit_btn.is_clicked(mouse_pos, clicked):
            choice = 'quit'
            running = False

        # Draw background
        screen.fill((0, 0, 0))
        for star in stars:
            star.update()
            star.draw(screen)

        # Draw title with shadow for retro effect
        shadow_surf = title_font.render("YOU WIN!", True, (100, 90, 10))
        shadow_rect = shadow_surf.get_rect(center=(WIDTH//2 + 4, title_y + 4))
        screen.blit(shadow_surf, shadow_rect)

        title_surf = title_font.render("YOU WIN!", True, (255, 232, 31))
        title_rect = title_surf.get_rect(center=(WIDTH//2, title_y))
        screen.blit(title_surf, title_rect)

        # Draw buttons
        play_again_btn.draw(screen)
        quit_btn.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    return choice