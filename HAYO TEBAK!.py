import pygame
import sys
import random
from pygame import mixer   

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hayo Tebak!")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)
RED = (255, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 50, 255)
GOLD = (255, 215, 0)

ASSETS = {
    "main_menu": pygame.image.load("main menu.png").convert_alpha(),
    "pilih_round": pygame.image.load("pilih round.png").convert_alpha(),
    "quit_game": pygame.image.load("quit game.png").convert_alpha(),
    "ingame": pygame.image.load("ingame.png").convert_alpha(),
    "balik_menu": pygame.image.load("balik menu.png").convert_alpha(),
    "pause": pygame.image.load("pause.png").convert_alpha(),
    "prize": pygame.image.load("prize.png").convert_alpha(),
    "winprize": pygame.image.load("winprizeIcon.png").convert_alpha(),
    "zonkprize": pygame.image.load("zonkprizeIcon.png").convert_alpha(),
    "seriprize": pygame.image.load("seriPrizeIcon.png").convert_alpha(),
    "win1": pygame.image.load("1 win.png").convert_alpha(),
    "win2": pygame.image.load("2 win.png").convert_alpha(),
    "seri": pygame.image.load("seri.png").convert_alpha(),
    "mute": pygame.image.load("mute.png").convert_alpha(),
    "unmute": pygame.image.load("unmute.png").convert_alpha()
}

FONTS = {
    "title": pygame.font.SysFont("lemonmilk", 47),
    "large": pygame.font.SysFont("lemonmilk", 32),
    "small": pygame.font.SysFont("lemonmilk", 27),
    "win": pygame.font.SysFont("lemonmilk", 30)
}

mixer.music.load("back music.ogg")
mixer.music.set_volume(0.5)

SOUNDS = {
    "masukIngame": mixer.Sound("masukgame.wav"),
    "effectSound": mixer.Sound("effectSound.wav"),
    "prizeSound": mixer.Sound("prizeSound.wav"),
    "winSound": mixer.Sound("winSound.wav")
}
for sound in SOUNDS.values():
    sound.set_volume(0.5)

class Player:
    def __init__(self, name, start_kredit):
        self.name = name
        self.kredit = start_kredit
        self.bid_sekarang = 0
        self.is_submitted = False

    def ubah_bid(self, amount):
        if not self.is_submitted:
            self.bid_sekarang += amount
            self.bid_sekarang = max(0, min(self.bid_sekarang, self.kredit))

    def submit_bid(self):
        self.is_submitted = True

    def reset_round(self):
        self.bid_sekarang = 0
        self.is_submitted = False

    def full_reset(self, start_kredit=1000):
        self.kredit = start_kredit
        self.reset_round()

class Player1(Player):
    def __init__(self):
        super().__init__("Player 1", 1000)
        self.color = BLUE

class Player2(Player):
    def __init__(self):
        super().__init__("Player 2", 1000)
        self.color = RED

class MysteryBox:
    def __init__(self):
        self.value = 0
        self.pilihan_hadiah = [-700, -500, -100, 0, 100, 500, 1000]

    def acak_isi(self):
        self.value = random.choice(self.pilihan_hadiah)
        return self.value

def draw_text(text, font, color, x, y, center=True):
    surface = font.render(text, True, color)
    rect = surface.get_rect()
    if center: rect.center = (x, y)
    else: rect.topleft = (x, y)
    screen.blit(surface, rect)

def draw_overlay(alpha=150):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, alpha))
    screen.blit(overlay, (0, 0))

def render_screen(layar, state):
    p1, p2 = state['p1'], state['p2']
    
    if layar in ["main_menu", "keluarApp"]:
        screen.blit(ASSETS["main_menu"], (0, 0))
        if layar == "keluarApp":
            draw_overlay(180)
            screen.blit(ASSETS["quit_game"], (56, 200))
            
    elif layar == "pilihRound":
        screen.blit(ASSETS["pilih_round"], (0, 0))
        
    elif layar in ["BIDDING", "tampil", "PAUSED", "CONFIRM_QUIT_TO_MENU"]:
        screen.blit(ASSETS["ingame"], (0, 0))
        
        draw_text(f"ROUND {state['round_saiki']} / {state['round_max']}", FONTS["large"], BLACK, WIDTH//2, 50)
        for p, x in [(p1, 200), (p2, 600)]:
            draw_text(p.name, FONTS["large"], p.color, x, 160)
            draw_text(f"Kredit: {p.kredit}", FONTS["small"], BLACK, x, 200)
            if p.is_submitted: draw_text("TERKUNCI", FONTS["large"], RED, x, 280)
            else: draw_text(f"Bid: {p.bid_sekarang}", FONTS["large"], BLACK, x, 280)
                
        if layar == "tampil":
            draw_overlay(150)
            screen.blit(ASSETS["prize"], (0, 0))
            
            if state['tampil_value'] == "BOX HANGUS":
                    screen.blit(ASSETS["seriprize"], (0, 0))
            elif state['box_value'] > 0: screen.blit(ASSETS["winprize"], (0, 0))
            else: screen.blit(ASSETS["zonkprize"], (0, 0))
                    
            draw_text("MISTERI BOX TERBUKA!", FONTS["small"], GRAY, WIDTH//2, 190)
            draw_text(state['tampil_title'], FONTS["large"], state['tampil_color'], WIDTH//2, 240)
            val_color = GREEN if state['tampil_value'].startswith("+") else RED
            draw_text(state['tampil_value'], FONTS["win"], val_color, WIDTH//2, 380)
            draw_text("Tekan SPASI untuk Lanjut", FONTS["small"], DARK_GRAY, WIDTH//2, 410)
            
        elif layar == "PAUSED":
            draw_overlay(150)
            screen.blit(ASSETS["pause"], (56, 200))
            
        elif layar == "CONFIRM_QUIT_TO_MENU":
            draw_overlay(150)
            screen.blit(ASSETS["balik_menu"], (56, 200))

    elif layar == "GAME_OVER":
        if p1.kredit < p2.kredit: screen.blit(ASSETS["win2"], (0, 0))
        elif p2.kredit < p1.kredit: screen.blit(ASSETS["win1"], (0, 0))
        else: screen.blit(ASSETS["seri"], (0, 0))
        
        draw_text("PERMAINAN SELESAI", FONTS["title"], BLACK, WIDTH//2, 150)
        winner_txt = "P1 MENANG!" if p1.kredit > p2.kredit else "P2 MENANG!" if p2.kredit > p1.kredit else "SERI!"
        draw_text(winner_txt, FONTS["large"], GOLD, WIDTH//2, 280)
        draw_text(f"P1: {p1.kredit} | P2: {p2.kredit}", FONTS["small"], BLACK, WIDTH//2, 330)
        draw_text("Tekan SPASI untuk Main Lagi", FONTS["small"], BLUE, WIDTH//2, 450)
        draw_text("Tekan ENTER untuk Menu Utama", FONTS["small"], GOLD, WIDTH//2, 500)

    if mixer.music.get_volume() > 0: screen.blit(ASSETS["mute"], (WIDTH - 100, 20))
    else: screen.blit(ASSETS["unmute"], (WIDTH - 100, 20))

def main():
    global screen
    clock = pygame.time.Clock()
    
    p1 = Player1()
    p2 = Player2()
    kotak_misteri = MysteryBox() 
    
    layar = "main_menu"
    previous_layar = ""
    is_fullscreen = False
    
    state = {
        'p1': p1, 'p2': p2,
        'round_max': 0, 'round_saiki': 1, 'box_value': 0,
        'tampil_title': "", 'tampil_value': "", 'tampil_color': BLACK
    }
    
    mixer.music.play(-1)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f:
                    is_fullscreen = not is_fullscreen
                    mode = pygame.FULLSCREEN if is_fullscreen else 0
                    screen = pygame.display.set_mode((WIDTH, HEIGHT), mode)
                elif event.key == pygame.K_m:
                    mixer.music.set_volume(0 if mixer.music.get_volume() > 0 else 0.5)

                elif layar == "main_menu":
                    if event.key in [pygame.K_1, pygame.K_2]:
                        SOUNDS["effectSound"].play()
                        layar = "pilihRound" if event.key == pygame.K_1 else "keluarApp"
                        
                elif layar == "keluarApp":
                    if event.key in [pygame.K_1, pygame.K_2, pygame.K_ESCAPE]:
                        SOUNDS["effectSound"].play()
                        if event.key == pygame.K_1: running = False
                        else: layar = "main_menu"
                        
                elif layar == "pilihRound":
                    if event.key == pygame.K_ESCAPE:
                        SOUNDS["effectSound"].play() 
                        layar = "main_menu"
                    elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3]:
                        state['round_max'] = 3 if event.key == pygame.K_1 else (5 if event.key == pygame.K_2 else 7)
                        state['round_saiki'] = 1
                        p1.full_reset()
                        p2.full_reset()
                        state['box_value'] = kotak_misteri.acak_isi()
                        layar = "BIDDING"
                        SOUNDS["masukIngame"].play() 

                elif layar == "BIDDING":
                    if event.key == pygame.K_ESCAPE:
                        SOUNDS["effectSound"].play()
                        previous_layar = layar
                        layar = "PAUSED"
                    else:
                        tombol_bidding = [pygame.K_w, pygame.K_s, pygame.K_LSHIFT, pygame.K_UP, pygame.K_DOWN, pygame.K_RSHIFT]
                        if event.key in tombol_bidding:
                            SOUNDS["effectSound"].play()
                            if event.key == pygame.K_w: p1.ubah_bid(50)
                            elif event.key == pygame.K_s: p1.ubah_bid(-50)
                            elif event.key == pygame.K_LSHIFT: p1.submit_bid()
                            elif event.key == pygame.K_UP: p2.ubah_bid(50)
                            elif event.key == pygame.K_DOWN: p2.ubah_bid(-50)
                            elif event.key == pygame.K_RSHIFT: p2.submit_bid()
                
                elif layar == "tampil":
                    if event.key == pygame.K_ESCAPE:
                        SOUNDS["effectSound"].play()
                        previous_layar = layar
                        layar = "PAUSED"
                    elif event.key == pygame.K_SPACE:
                        state['round_saiki'] += 1
                        if state['round_saiki'] > state['round_max'] or p1.kredit <= 0 or p2.kredit <= 0:
                            SOUNDS["winSound"].play()
                            layar = "GAME_OVER"
                        else:
                            p1.reset_round()
                            p2.reset_round()
                            state['box_value'] = kotak_misteri.acak_isi()
                            layar = "BIDDING"
                            SOUNDS["masukIngame"].play() 

                elif layar == "PAUSED":
                    if event.key in [pygame.K_1, pygame.K_2, pygame.K_ESCAPE]:
                        SOUNDS["effectSound"].play()
                        if event.key == pygame.K_2: layar = "CONFIRM_QUIT_TO_MENU"
                        else: layar = previous_layar

                elif layar == "CONFIRM_QUIT_TO_MENU":
                    if event.key in [pygame.K_1, pygame.K_2, pygame.K_ESCAPE]:
                        SOUNDS["effectSound"].play()
                        layar = "main_menu" if event.key == pygame.K_1 else "PAUSED"

                elif layar == "GAME_OVER":
                    if event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                        SOUNDS["effectSound"].play()
                        layar = "main_menu" if event.key == pygame.K_RETURN else "pilihRound"

        if layar == "BIDDING" and p1.is_submitted and p2.is_submitted:
            winner = p1 if p1.bid_sekarang > p2.bid_sekarang else (p2 if p2.bid_sekarang > p1.bid_sekarang else None)
            
            if winner:
                winner.kredit -= winner.bid_sekarang
                winner.kredit += state['box_value']
                state['tampil_color'] = winner.color
                
                if state['box_value'] > 0:
                    state['tampil_title'] = f"{winner.name} Menang Box!"
                    state['tampil_value'] = f"+{state['box_value']} KREDIT"
                elif state['box_value'] < 0:
                    state['tampil_title'] = f"{winner.name} Kena Minus!"
                    state['tampil_value'] = f"{state['box_value']} KREDIT"
                else:
                    state['tampil_title'] = f"{winner.name} Buka Box!"
                    state['tampil_value'] = "ZONK!"
            else: 
                state['tampil_title'] = "PENAWARAN SERI!"
                state['tampil_value'] = "BOX HANGUS"
                state['tampil_color'] = DARK_GRAY
                
            layar = "tampil"
            SOUNDS["prizeSound"].play()

        screen.fill(BLACK) 
        render_screen(layar, state)
        
        pygame.display.flip()
        clock.tick(30)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__": 
    main()