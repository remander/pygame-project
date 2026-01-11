'''
Project Name: Death Star Disable
File Name: inventory.py
Date: 24 May 2025
Description: Defines the inventory management system for the player (list structure).
'''

from settings import *

class Inventory:
    """
    Manages player's inventory slots, active tab input, and drawing.
    """

    # Constants for inventory display
    SLOT_SIZE = 40
    SLOTS_PER_ROW = 8
    BG_COLOR = (50, 50, 50)
    BORDER_COLOR = (200, 200, 200)
    ACTIVE_COLOR = (255, 215, 0)

    def __init__(self, max_slots=8):
        self.max_slots = max_slots
        self.items = []
        self.active_slot = 0

    # Input handling for cycling through inventory slots
    def input(self):
        keys = pygame.key.get_pressed()

        # Arrow‑key slot cycling
        if keys[pygame.K_RIGHT]:
            self.active_slot = (self.active_slot + 1) % self.max_slots
        elif keys[pygame.K_LEFT]:
            self.active_slot = (self.active_slot - 1) % self.max_slots

        # Number keys 1…max_slots
        for i in range(self.max_slots):
            if keys[pygame.K_1 + i]:
                self.active_slot = i

    # Adds an item to the inventory if there is space
    def add(self, item):
        if len(self.items) < self.max_slots:
            self.items.append(item)
            return True
        return False

    # Removes an item from the inventory
    def remove(self, item):
        if item in self.items:
            self.items.remove(item)
            self.active_slot = min(self.active_slot, len(self.items) - 1)

    # Draws the inventory slots and items on the given surface
    def draw(self, surface):
        rows = (self.max_slots + self.SLOTS_PER_ROW - 1) // self.SLOTS_PER_ROW
        w = self.SLOTS_PER_ROW * self.SLOT_SIZE
        h = rows * self.SLOT_SIZE
        bg = pygame.Rect(10, WINDOW_HEIGHT - h - 10, w, h)
        pygame.draw.rect(surface, self.BG_COLOR, bg)
        for i in range(self.max_slots):
            row, col = divmod(i, self.SLOTS_PER_ROW)
            slot = pygame.Rect(
                10 + col * self.SLOT_SIZE,
                WINDOW_HEIGHT - (rows - row) * self.SLOT_SIZE - 10,
                self.SLOT_SIZE,
                self.SLOT_SIZE,
            )
            color = self.ACTIVE_COLOR if i == self.active_slot else self.BORDER_COLOR
            width = 3 if i == self.active_slot else 1
            pygame.draw.rect(surface, color, slot, width)
            if i < len(self.items):
                itm = self.items[i]
                surface.blit(itm.icon, (slot.x + 4, slot.y + 4))
                if slot.collidepoint(pygame.mouse.get_pos()):
                    itm.tooltip.draw(surface)

    # Updates the inventory state and draws it on the display surface
    def update(self, display_surface, dt):
        self.input()
        self.draw(display_surface)