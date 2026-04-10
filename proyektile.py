import pygame
import math
import random

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, width, height, color):
        super().__init__()
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.color = color
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = speed
        self.damage = 10

    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()
class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Peluru musuh biasanya berbentuk kotak atau oval sederhana berwarna merah
        self.image = pygame.Surface((5, 15))
        self.image.fill((255, 50, 50)) # Warna Merah
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 8 # Kecepatan peluru musuh ke bawah

    def update(self):
        self.rect.y += self.speed # Menuju ke bawah layar
        if self.rect.top > 800:
            self.kill()

class AnimatedBullet(Projectile):
    def __init__(self, x, y):
        super().__init__(x, y, speed=15, width=4, height=25, color=(255, 255, 100))
        self.animation_timer = 0
        self.flicker_speed = 0.2

    def update(self):
        super().update()
        self.animation_timer += self.flicker_speed
        self.image.fill((0, 0, 0, 0))
        current_height = 20 + math.sin(self.animation_timer * 10) * 5
        alpha = random.randint(180, 255)
        color_with_alpha = (self.color[0], self.color[1], self.color[2], alpha)
        pygame.draw.line(self.image, color_with_alpha, (2, 0), (2, current_height), 4)

class BigMissile(Projectile):
    def __init__(self, x, y):
        super().__init__(x, y, speed=7, width=12, height=50, color=(255, 50, 50))
        self.damage = 100
        self.aoe_radius = 150

    def update(self):
        super().update()
        self.image.fill((0, 0, 0, 0))
        pygame.draw.ellipse(self.image, (255, 165, 0), [0, 0, 12, 50])
        pygame.draw.ellipse(self.image, (255, 0, 0), [2, 10, 8, 30])

    def explode(self, enemy_group):
        hits = []
        for enemy in enemy_group:
            dist = math.hypot(self.rect.centerx - enemy.rect.centerx, self.rect.centery - enemy.rect.centery)
            if dist <= self.aoe_radius:
                enemy.take_damage(self.damage)
                hits.append(enemy)
        return hits