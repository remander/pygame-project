'''
Project Name: Death Star Disable
File Name: minimap.py
Date: 24 May 2025
Description: Defines the Minimap class for displaying a scaled-down version of the game map. Also includes player and enemy positions, room tooltips, and active room labels.
'''

from settings import *
import random

class Minimap:
    def __init__(self, game, width=200, padding=10):
        """
        game: your Game instance, so we can pull player, enemies, map size
        width: width in pixels of the minimap
        padding: distance from screen edges
        """
        self.game = game
        self.width = width
        # preserve aspect ratio
        self.height = int(self.width * MAP_HEIGHT / MAP_WIDTH)
        # create a small surface for the map
        self.surface = pygame.Surface((self.width, self.height))
        self.rect = self.surface.get_rect(topleft=(padding + 20, padding + 30))
        self.padding = padding

    def draw(self, display_surf):
        # draw detailed map background scaled to minimap
        if hasattr(self.game, 'ground_map_surface'):
            map_scaled = pygame.transform.scale(self.game.ground_map_surface, (self.width, self.height))
            self.surface.blit(map_scaled, (0, 0))
        else:
            self.surface.fill((30, 30, 30))

        # darken rooms whose lights are off (not visited)
        for rm in self.game.rooms:
            label = rm['label']
            if label not in self.game.visited_rooms:
                r = rm['rect']
                rx = int(r.x / MAP_WIDTH * self.width)
                ry = int(r.y / MAP_HEIGHT * self.height)
                rw = int(r.width / MAP_WIDTH * self.width)
                rh = int(r.height / MAP_HEIGHT * self.height)
                overlay = pygame.Surface((rw, rh), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                self.surface.blit(overlay, (rx, ry))

        # border around minimap
        pygame.draw.rect(self.surface, (200, 200, 200), self.surface.get_rect(), 1)

        # display active room label below minimap
        active_label = 'None'
        player_pos = self.game.player.rect.center
        for room in self.game.rooms:
            if room['rect'].collidepoint(player_pos):
                active_label = room['label']
                break

        # prepare font
        font = pygame.font.Font(
            join(BASE_DIR, 'assets', 'VCR_OSD_MONO_1.001.ttf'),
            18
        )
        text = f"{active_label}"

        # first, draw the shadow (black, 2px lower)
        shadow_surf = font.render(text, True, (0, 0, 0))
        shadow_rect = shadow_surf.get_rect(
            midtop=(self.rect.centerx, self.rect.bottom + 8)
        )
        shadow_rect.y += 2
        display_surf.blit(shadow_surf, shadow_rect)

        # then draw the main text (white) exactly at the intended spot
        text_surf = font.render(text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(
            midtop=(self.rect.centerx, self.rect.bottom + 8)
        )
        display_surf.blit(text_surf, text_rect)

        # interact for room tooltip
        mx, my = pygame.mouse.get_pos()
        if self.rect.collidepoint((mx, my)):
            # relative pos
            lx = mx - self.rect.x
            ly = my - self.rect.y
            for rm in self.game.rooms:
                r = rm['rect']
                rx = int(r.x / MAP_WIDTH * self.width)
                ry = int(r.y / MAP_HEIGHT * self.height)
                rw = int(r.width / MAP_WIDTH * self.width)
                rh = int(r.height / MAP_HEIGHT * self.height)
                if rx <= lx <= rx + rw and ry <= ly <= ry + rh:
                    # show tooltip with description
                    desc = rm.get('label', '')
                    tip_surf = font.render(desc, True, (255, 255, 0))
                    tip_bg = pygame.Surface((tip_surf.get_width() + 4, tip_surf.get_height() + 4))
                    tip_bg.fill((0, 0, 0))
                    display_surf.blit(tip_bg, (mx + 10, my + 10))
                    display_surf.blit(tip_surf, (mx + 12, my + 12))
                    break

        # helper to map world → minimap coords
        def to_minimap(pos):
            mx = int(pos[0] / MAP_WIDTH * self.width)
            my = int(pos[1] / MAP_HEIGHT * self.height)
            return (mx, my)

        # draw player
        p_pos = to_minimap(self.game.player.rect.center)
        pygame.draw.circle(self.surface, (0, 255, 0), p_pos, 4)

        # draw enemies
        for e in self.game.enemy_sprites:
            e_pos = to_minimap(e.rect.center)
            pygame.draw.circle(self.surface, (255, 0, 0), e_pos, 2)

        for i in self.game.item_sprites:
            i_pos = to_minimap(i.rect.center)
            pygame.draw.rect(self.surface, (255, 215, 0), (*i_pos, 3, 3))

        # blit to main display
        display_surf.blit(self.surface, self.rect)