import pygame
import sys
import random
from karakter import RedStorm, BlueFlash, GreenSentinel, Enemy, BossEnemy

pygame.init()
WIDTH, HEIGHT = 600, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shooting Plane PBO")
clock = pygame.time.Clock()

# Load Assets
bg_img = pygame.image.load("SHOOTING-PLANE/asset/image/bg-2.jpg").convert()
bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))
shoot_sfx = pygame.mixer.Sound("SHOOTING-PLANE/asset/backsound/freesound_community-shoot-4-102361.mp3")

p1_img = pygame.image.load("SHOOTING-PLANE/asset/image/pesawat-1 (1).png").convert_alpha()
p2_img = pygame.image.load("SHOOTING-PLANE/asset/image/pesawat-2 (1).png").convert_alpha()
p3_img = pygame.image.load("SHOOTING-PLANE/asset/image/pesaawat-3 (1).png").convert_alpha()
e1_img = pygame.image.load("SHOOTING-PLANE/asset/image/enemy-1.png").convert_alpha()
e2_img = pygame.image.load("SHOOTING-PLANE/asset/image/enemy-2.png").convert_alpha()
e3_img = pygame.image.load("SHOOTING-PLANE/asset/image/enemy-3.png").convert_alpha()
boss_img = pygame.image.load("SHOOTING-PLANE/asset/image/boss-enemy.png").convert_alpha()

def scale(img, w, h): return pygame.transform.scale(img, (w, h))
p1_img, p2_img, p3_img = scale(p1_img, 60, 60), scale(p2_img, 60, 60), scale(p3_img, 60, 60)
e1_img, e2_img, e3_img = scale(e1_img, 50, 50), scale(e2_img, 55, 55), scale(e3_img, 60, 60)
boss_img = scale(boss_img, 200, 200)

def show_menu():
    while True:
        # 1. Gambar background dulu (Paling Bawah)
        screen.blit(bg_img, (0, 0))
        
        # 2. Baru gambar teks di atasnya
        font = pygame.font.SysFont("Impact", 40)
        title_surface = font.render("PILIH PESAWAT", True, (255, 255, 0))
        screen.blit(title_surface, (WIDTH//2 - 120, 150))
        
        # Gambar pesawat pilihan
        screen.blit(p1_img, (120, 300))
        screen.blit(p2_img, (270, 300))
        screen.blit(p3_img, (420, 300))
        
        # Info teks tambahan
        info = pygame.font.SysFont("Arial", 18)
        screen.blit(info.render("1: RED (HP+)", True, (255,255,255)), (110, 370))
        screen.blit(info.render("2: BLUE (SPD+)", True, (255,255,255)), (255, 370))
        screen.blit(info.render("3: GREEN (BAL)", True, (255,255,255)), (410, 370))
        
        # 3. WAJIB: Update layar agar muncul
        pygame.display.flip() 
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: return "red"
                if event.key == pygame.K_2: return "blue"
                if event.key == pygame.K_3: return "green"

def show_message_screen(title, score, color):
    while True:
        screen.fill((0, 0, 0))
        font_title = pygame.font.SysFont("Impact", 60)
        font_score = pygame.font.SysFont("Arial", 30)
        font_hint = pygame.font.SysFont("Arial", 20)
        
        screen.blit(font_title.render(title, True, color), (WIDTH//2 - 130, HEIGHT//2 - 100))
        screen.blit(font_score.render(f"SCORE: {score}", True, (255,255,255)), (WIDTH//2 - 50, HEIGHT//2))
        screen.blit(font_hint.render("Tekan 'R' Menu Utama atau 'Q' Keluar", True, (200,200,200)), (WIDTH//2 - 140, HEIGHT//2 + 80))
        
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r: return True
                if event.key == pygame.K_q: pygame.quit(); sys.exit()

def main():
    while True:
        choice = show_menu()
        if choice == "red": player = RedStorm(WIDTH//2, HEIGHT-100, p1_img, shoot_sfx)
        elif choice == "blue": player = BlueFlash(WIDTH//2, HEIGHT-100, p2_img, shoot_sfx)
        else: player = GreenSentinel(WIDTH//2, HEIGHT-100, p3_img, shoot_sfx)

        all_sprites = pygame.sprite.Group(player)
        enemies = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        enemy_bullets = pygame.sprite.Group() # Grup baru untuk peluru musuh
        missiles = pygame.sprite.Group()
        
        score = 0
        boss_spawned = False
        boss_instance = None
        bg_y = 0
        active = True
        game_result = "lose"

        while active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_x:
                    m = player.fire_missile()
                    if m: all_sprites.add(m); missiles.add(m)

            # Auto Shoot Player
            b = player.auto_shoot()
            if b: all_sprites.add(b); bullets.add(b)

            # --- LOGIKA SERANGAN BOSS ---
            if boss_instance:
                boss_shots = boss_instance.shoot()
                if boss_shots:
                    for shot in boss_shots:
                        all_sprites.add(shot)
                        enemy_bullets.add(shot)

            # Spawning Musuh Biasa
            if score < 2500:
                if random.random() < 0.02:
                    c = random.choice([(e1_img, 50, 2), (e2_img, 100, 3), (e3_img, 150, 4)])
                    en = Enemy(random.randint(50, WIDTH-50), -50, c[0], c[2], 20, c[1])
                    all_sprites.add(en); enemies.add(en)
            elif not boss_spawned:
                boss_instance = BossEnemy(WIDTH//2, 100, boss_img)
                all_sprites.add(boss_instance); enemies.add(boss_instance)
                boss_spawned = True

            all_sprites.update()

            # --- DETEKSI TABRAKAN ---
            
            # 1. Peluru Player vs Musuh
            for b in bullets:
                hits = pygame.sprite.spritecollide(b, enemies, False)
                for h in hits:
                    h.take_damage(20); b.kill()
                    if h.health <= 0:
                        score += h.score_val
                        if h == boss_instance:
                            game_result = "win"; active = False

            # 2. Peluru Bos vs Player
            if pygame.sprite.spritecollide(player, enemy_bullets, True):
                player.take_damage(20) # Pemain kena damage dari peluru bos

            # 3. Rudal Player vs Musuh
            for m in missiles:
                if pygame.sprite.spritecollide(m, enemies, False):
                    m.explode(enemies); m.kill()
                    if boss_instance and boss_instance.health <= 0:
                        game_result = "win"; active = False

            # 4. Tabrakan Langsung atau Darah Habis
            if pygame.sprite.spritecollide(player, enemies, False) or player.health <= 0:
                game_result = "lose"; active = False

            # Render (Sama seperti sebelumnya)
            screen.blit(bg_img, (0, bg_y)); screen.blit(bg_img, (0, bg_y - HEIGHT))
            all_sprites.draw(screen)
            # ... draw score dan health bar ...
            pygame.display.flip()
            clock.tick(60)

        # Hasil Akhir
        if game_result == "win":
            if not show_message_screen("YOU WIN!", score, (0, 255, 0)): break
        else:
            if not show_message_screen("GAME OVER", score, (255, 0, 0)): break

if __name__ == "__main__": main()