'''
Project Name: Death Star Disable
File Name: settings.py
Date: 24 May 2025
Description: Defines the global settings and constants for the game. Also where the slider settings are defined.
'''

import pygame 
from os.path import join 
from os import walk
from pytmx import load_pygame
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))

WINDOW_WIDTH, WINDOW_HEIGHT = 1280,720 
TILE_SIZE = 64
FPS = 60
SFX_VOLUME = 0.5  # default sound effects volume (0.0 to 1.0)
MUSIC_VOLUME = 0.3  # default background music volume (0.0 to 1.0)
CONTROL_SCHEME = "WASD"  # or "ARROWS"
pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

tmx_data = load_pygame(join(BASE_DIR, 'data', "game_map.tmx"))

# Map size in tiles
map_width_tiles = tmx_data.width
map_height_tiles = tmx_data.height

# Tile size
tile_width = tmx_data.tilewidth
tile_height = tmx_data.tileheight

MAP_WIDTH = map_width_tiles * tile_width
MAP_HEIGHT = map_height_tiles * tile_height

MUSIC_VOLUME = 0.3  # default background music volume (0.0 to 1.0)
MUSIC_VOLUME = 0.3  # default background music volume (0.0 to 1.0)
SFX_VOLUME = 0.5  # default sound effects volume (0.0 to 1.0)
BRIGHTNESS = 1.0  # screen brightness multiplier (0.5 to 1.5)
THEME = "Light"  # UI theme: Light or Dark
