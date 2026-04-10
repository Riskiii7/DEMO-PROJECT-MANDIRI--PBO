import pygame
import random
from proyektile import AnimatedBullet, BigMissile, EnemyBullet

# --- PARENT CLASS UTAMA ---
class Char(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, image, health):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = speed
        self.health = health
        self.max_health = health

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()
            


# --- CHILD CLASS UNTUK PLAYER ---
class Player(Char):
    def __init__(self, x, y, image, shoot_sound):
        super().__init__(x, y, 6, image, 100)
        self.shoot_sound = shoot_sound
        self.shoot_delay = 200
        self.last_shot = 0
        self.missile_cooldown = 10000
        self.last_missile = -10000

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0: self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < 600: self.rect.x += self.speed
        if keys[pygame.K_UP] and self.rect.top > 0: self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.bottom < 800: self.rect.y += self.speed

    def auto_shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            self.shoot_sound.play()
            return AnimatedBullet(self.rect.centerx, self.rect.top)
        return None

    def fire_missile(self):
        now = pygame.time.get_ticks()
        if now - self.last_missile > self.missile_cooldown:
            self.last_missile = now
            return BigMissile(self.rect.centerx, self.rect.top)
        return None

# Variasi Pesawat (Polymorphism)
class RedStorm(Player):
    def __init__(self, x, y, image, shoot_sound):
        super().__init__(x, y, image, shoot_sound)
        self.health, self.max_health, self.speed, self.shoot_delay = 200, 200, 4, 350

class BlueFlash(Player):
    def __init__(self, x, y, image, shoot_sound):
        super().__init__(x, y, image, shoot_sound)
        self.health, self.max_health, self.speed, self.shoot_delay = 70, 70, 9, 120

class GreenSentinel(Player):
    def __init__(self, x, y, image, shoot_sound):
        super().__init__(x, y, image, shoot_sound)
        self.health, self.max_health, self.speed, self.shoot_delay = 100, 100, 6, 220

# --- CHILD CLASS UNTUK MUSUH ---
class Enemy(Char):
    def __init__(self, x, y, image, speed, health, score_val):
        super().__init__(x, y, speed, image, health)
        self.score_val = score_val

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > 800:
            self.kill()

class BossEnemy(Enemy):
    def __init__(self, x, y, image):
        super().__init__(x, y, image, 2, 1000, 5000)
        self.direction = 1
        self.last_shot = 0
        self.shoot_delay = 1000 # Bos menembak setiap 1 detik

    def update(self):
        # Gerak Kiri-Kanan
        self.rect.x += self.speed * self.direction
        if self.rect.right >= 600 or self.rect.left <= 0:
            self.direction *= -1

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            # Menembak 2 peluru sekaligus dari sisi kiri dan kanan bos
            b1 = EnemyBullet(self.rect.left + 50, self.rect.bottom)
            b2 = EnemyBullet(self.rect.right - 50, self.rect.bottom)
            return [b1, b2]
        return None