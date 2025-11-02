import pygame
import sys
import math

class KaooaGame:
    def __init__(self):
        pygame.init()
        self.WINDOW_WIDTH = 1000
        self.WINDOW_HEIGHT = 800
        self.window = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption("Kaooa: Crows vs Vulture")
        self.load_images()
        self.init_game_state()
        self.font = pygame.font.Font(None, 50)

    def load_images(self):
        self.star_image = pygame.image.load("star.png")
        star_rect = self.star_image.get_rect()
        scaled_star_size = (star_rect.width // 2, star_rect.height // 2)
        self.star_image = pygame.transform.scale(self.star_image, scaled_star_size)
        self.star_rect = self.star_image.get_rect()
        self.star_rect.x = self.WINDOW_WIDTH // 4
        self.star_rect.y = self.WINDOW_HEIGHT // 4

        self.vulture_image = pygame.image.load("vulture.png")
        original_vulture_rect = self.vulture_image.get_rect()
        scaled_vulture_size = (original_vulture_rect.width // 16, original_vulture_rect.height // 16)
        self.vulture_image = pygame.transform.scale(self.vulture_image, scaled_vulture_size)

        self.crow_image = pygame.image.load("crow.png")
        original_crow_rect = self.crow_image.get_rect()
        scaled_crow_size = (original_crow_rect.width // 16, original_crow_rect.height // 16)
        self.crow_image = pygame.transform.scale(self.crow_image, scaled_crow_size)

        self.game_over = pygame.image.load("game_over.png")
        scaled_game_over = (self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
        self.game_over = pygame.transform.scale(self.game_over, scaled_game_over)

        self.flipped_vulture = pygame.transform.flip(self.vulture_image, True, False)
        self.flipped_crow = pygame.transform.flip(self.crow_image, True, False)

    def init_game_state(self):
        self.background_color = (248, 200, 220)
        self.vulture_started = 0
        self.crow_positions = []
        for i in range(7):
            x = self.WINDOW_WIDTH - self.vulture_image.get_width() - 200
            y = i * (self.WINDOW_HEIGHT // 9) + 50
            self.crow_positions.append([x, y])
        self.vulture_position = [100, 300]
        self.vulture_died = -1
        self.display_position = (0, 0)
        self.highlighted_position = None
        self.crow_index = -1
        self.vulture_highlighted = False
        self.dragging = False
        self.previous_crow_position = [(), (), (), (), (), (), (), ()]
        self.occupied_crow_positions = []
        self.crow_started = -1
        self.occupied_vulture_position = []
        self.star_end_points = [(253,378),(400,335),(447,202),(537,317),(690,315),(599,428),(647,559),(503,516),(377,598),(379,460),(253,378)]
        self.crows_died = 0
        self.current_player = "VULTURE"
        self.occupied_positions = [-1,-1,-1,-1,-1,-1,-1,-1,-1,-1]
        self.crows_validpos = {(1,9):0,(0,2,3,9):1,(1,3):2,(1,2,5,4):3,(3,5):4,(3,4,6,7):5,(5,7):6,(5,8,6,9):7,(7,9):8,(0,7,1,8):9}
        self.vulture_dict = {(1,9,3,7):0,(0,2,3,9,4,8):1,(1,3,5,9):2,(1,2,5,4,0,6):3,(3,5,1,7):4,(3,4,6,7,2,8):5,(5,7,3,9):6,(5,8,6,9,0,4):7,(7,9,1,5):8,(0,7,1,8,2,6):9}
        self.death_dict = {(0,3):1,(0,7):9,(1,4):3,(1,8):9,(2,5):3,(2,9):1,(3,6):5,(4,7):5,(5,8):7,(6,9):7}
        self.crow_starting_positions = [[738, 50], [738, 138], [738, 226], [738, 314], [738, 402], [738, 490], [738, 578]]
        self.crow_count = 0

    def get_nearest_star_point(self, pos):
        min_dist = float('inf')
        nearest = None
        for i, pt in enumerate(self.star_end_points[:-1]):  # skip duplicate last point
            dist = math.hypot(pt[0] - pos[0], pt[1] - pos[1])
            if dist < min_dist:
                min_dist = dist
                nearest = i
        return nearest

    def valid_crowmove(self, prev_indx, new_indx):
        for position, value in self.crows_validpos.items():
            if value == prev_indx:
                if new_indx in position:
                    return True
        return False

    def valid_vulturemove(self, prev_indx, new_indx):
        for position, value in self.vulture_dict.items():
            if value == prev_indx:
                if new_indx in position:
                    return True
        return False

    def check_vulture_death(self, vulture_pos):
        indx = self.get_nearest_star_point(vulture_pos)
        for position, value in self.vulture_dict.items():
            if value == indx:
                if all(self.occupied_positions[i] != -1 for i in position):
                    return True
        return False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, position in enumerate(self.crow_positions):
                    crow_rect = pygame.Rect(position, self.crow_image.get_size())
                    if crow_rect.collidepoint(event.pos) and self.current_player == "CROW":
                        self.highlighted_position = position
                        self.crow_index = i
                        self.vulture_highlighted = False
                        self.dragging = True
                        self.previous_crow_position[self.crow_index] = self.crow_positions[self.crow_index]
                vulture_rect = pygame.Rect(self.vulture_position, self.vulture_image.get_size())
                if vulture_rect.collidepoint(event.pos) and self.current_player == "VULTURE":
                    self.highlighted_position = self.vulture_position
                    self.vulture_highlighted = True
                    self.crow_index = -1
                    self.dragging = True
                    self.previous_crow_position[7] = self.vulture_position
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging = False
                release_position = event.pos
                if self.vulture_highlighted and self.current_player == "VULTURE":
                    nearest = self.get_nearest_star_point(release_position)
                    if nearest is not None and self.occupied_positions[nearest] == -1:
                        prev_indx = self.get_nearest_star_point(self.previous_crow_position[7])
                        if self.vulture_started == 0:
                            self.vulture_started = 1
                            self.occupied_positions[nearest] = 1
                            pt = self.star_end_points[nearest]
                            self.vulture_position = [pt[0] - self.vulture_image.get_width() // 2,
                                                     pt[1] - self.vulture_image.get_height() // 2]
                            self.previous_crow_position[7] = self.vulture_position
                            self.current_player = "CROW"
                        elif self.valid_vulturemove(prev_indx, nearest):
                            self.occupied_positions[prev_indx] = -1
                            self.occupied_positions[nearest] = 1
                            pt = self.star_end_points[nearest]
                            self.vulture_position = [pt[0] - self.vulture_image.get_width() // 2,
                                                     pt[1] - self.vulture_image.get_height() // 2]
                            self.previous_crow_position[7] = self.vulture_position
                            self.current_player = "CROW"
                            # Check for vulture eating a crow
                            for (a, b), crow_idx in self.death_dict.items():
                                if (prev_indx, nearest) == (a, b) or (prev_indx, nearest) == (b, a):
                                    if self.occupied_positions[crow_idx] != -1:
                                        self.crows_died += 1
                                        self.occupied_positions[crow_idx] = -1
                                        # Remove crow from board
                                        for i, pos in enumerate(self.crow_positions):
                                            crow_pt = self.get_nearest_star_point(pos)
                                            if crow_pt == crow_idx:
                                                self.crow_positions[i] = [self.WINDOW_WIDTH, self.WINDOW_HEIGHT]
                        else:
                            # Invalid move, snap back
                            pt = self.star_end_points[prev_indx]
                            self.vulture_position = [pt[0] - self.vulture_image.get_width() // 2,
                                                     pt[1] - self.vulture_image.get_height() // 2]
                            self.previous_crow_position[7] = self.vulture_position
                            self.current_player = "VULTURE"
                    else:
                        # Occupied or invalid, snap back
                        prev_indx = self.get_nearest_star_point(self.previous_crow_position[7])
                        pt = self.star_end_points[prev_indx]
                        self.vulture_position = [pt[0] - self.vulture_image.get_width() // 2,
                                                 pt[1] - self.vulture_image.get_height() // 2]
                        self.previous_crow_position[7] = self.vulture_position
                        self.current_player = "VULTURE"
                elif not self.vulture_highlighted and self.current_player == "CROW":
                    nearest = self.get_nearest_star_point(release_position)
                    if nearest is not None and self.occupied_positions[nearest] == -1:
                        if self.crow_count < 7:
                            self.crow_count += 1
                            pt = self.star_end_points[nearest]
                            self.crow_positions[self.crow_index] = [pt[0] - self.crow_image.get_width() // 2,
                                                                    pt[1] - self.crow_image.get_height() // 2]
                            self.previous_crow_position[self.crow_index] = self.crow_positions[self.crow_index]
                            self.occupied_positions[nearest] = 1
                            self.current_player = "VULTURE"
                        else:
                            prev_indx = self.get_nearest_star_point(self.previous_crow_position[self.crow_index])
                            if self.valid_crowmove(prev_indx, nearest):
                                self.occupied_positions[prev_indx] = -1
                                self.occupied_positions[nearest] = 1
                                pt = self.star_end_points[nearest]
                                self.crow_positions[self.crow_index] = [pt[0] - self.crow_image.get_width() // 2,
                                                                        pt[1] - self.crow_image.get_height() // 2]
                                self.previous_crow_position[self.crow_index] = self.crow_positions[self.crow_index]
                                self.current_player = "VULTURE"
                            else:
                                # Invalid move, snap back
                                pt = self.star_end_points[prev_indx]
                                self.crow_positions[self.crow_index] = [pt[0] - self.crow_image.get_width() // 2,
                                                                        pt[1] - self.crow_image.get_height() // 2]
                                self.previous_crow_position[self.crow_index] = self.crow_positions[self.crow_index]
                                self.current_player = "CROW"
                    else:
                        # Occupied or invalid, snap back
                        prev_indx = self.get_nearest_star_point(self.previous_crow_position[self.crow_index])
                        pt = self.star_end_points[prev_indx]
                        self.crow_positions[self.crow_index] = [pt[0] - self.crow_image.get_width() // 2,
                                                                pt[1] - self.crow_image.get_height() // 2]
                        self.previous_crow_position[self.crow_index] = self.crow_positions[self.crow_index]
                        self.current_player = "CROW"
                # Check win condition
                if self.vulture_started == 1 and self.check_vulture_death(self.vulture_position):
                    self.vulture_died = 0
            elif event.type == pygame.MOUSEMOTION and self.dragging:
                if self.vulture_highlighted:
                    self.vulture_position = (
                        event.pos[0] - self.vulture_image.get_width() // 2,
                        event.pos[1] - self.vulture_image.get_height() // 2,
                    )
                elif self.crow_index != -1:
                    self.crow_positions[self.crow_index] = (
                        event.pos[0] - self.crow_image.get_width() // 2,
                        event.pos[1] - self.crow_image.get_height() // 2,
                    )

    def draw(self):
        self.window.fill(self.background_color)
        self.window.blit(self.star_image, self.star_rect)
        for i, position in enumerate(self.crow_positions):
            if self.highlighted_position == position:
                pygame.draw.rect(
                    self.window,
                    (255, 255, 0),
                    (*position, self.vulture_image.get_width(), self.vulture_image.get_height()),
                    5,
                )
            self.window.blit(self.flipped_crow, position)
        self.window.blit(self.vulture_image, self.vulture_position)
        message = "VULTURE WON"
        mess = "CROW WON"
        if self.crows_died == 4:
            text_surface = self.font.render(message, True, (255, 0, 0))
            self.window.blit(self.game_over, self.display_position)
            text_rect = text_surface.get_rect(center=(self.WINDOW_WIDTH // 2, self.WINDOW_HEIGHT // 6))
            self.window.blit(text_surface, text_rect)
        if self.vulture_died == 0:
            text_surface = self.font.render(mess, True, (0, 255, 0))
            self.window.blit(self.game_over, self.display_position)
            text_rect = text_surface.get_rect(center=(self.WINDOW_WIDTH // 2, self.WINDOW_HEIGHT // 6))
            self.window.blit(text_surface, text_rect)
        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.draw()

if __name__ == "__main__":
    game = KaooaGame()
    game.run()