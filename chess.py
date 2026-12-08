import os
import sys
import pygame

# =====================================================================
#  SET THIS: full path to the folder that contains the piece images
#  Windows example:   ASSETS_PATH = r"C:\Users\You\Desktop\chess\images"
#  Mac/Linux example: ASSETS_PATH = "/home/you/chess/images"
#  Leave it as "" to use an "images" folder next to this script.
#
#  Expected file names (png/jpg/jpeg/webp):
#  white_pawn, white_queen, white_king, white_knight, white_rook, white_bishop
#  black_pawn, black_queen, black_king, black_knight, black_rook, black_bishop
# =====================================================================
ASSETS_PATH = r"C:\Users\hazem\Desktop\chess"

pygame.init()

WIDTH = 1000
HEIGHT = 900
try:
    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE)
except Exception:
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Two-Player Chess Game')

font = pygame.font.Font(None, 30)
medium_font = pygame.font.Font(None, 50)
big_font = pygame.font.Font(None, 56)

timer = pygame.time.Clock()
fps = 60

# ---------- colors ----------
LIGHT = (211, 211, 211)
DARK = (169, 169, 169)
GRAY = (128, 128, 128)
GOLD = (255, 215, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
DARK_RED = (139, 0, 0)
DARK_BLUE = (0, 0, 139)

# ---------- game state ----------
START_PIECES = ['rook', 'knight', 'bishop', 'king', 'queen', 'bishop', 'knight', 'rook',
                'pawn', 'pawn', 'pawn', 'pawn', 'pawn', 'pawn', 'pawn', 'pawn']
START_WHITE = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0),
               (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1)]
START_BLACK = [(0, 7), (1, 7), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7), (7, 7),
               (0, 6), (1, 6), (2, 6), (3, 6), (4, 6), (5, 6), (6, 6), (7, 6)]

white_pieces = list(START_PIECES)
white_locations = list(START_WHITE)
black_pieces = list(START_PIECES)
black_locations = list(START_BLACK)
captured_pieces_white = []
captured_pieces_black = []

# 0 white select piece, 1 white select destination, 2 black select piece, 3 black select destination
turn_step = 0
selection = 100
valid_moves = []
white_options = []
black_options = []

counter = 0
winner = ''
game_over = False

# ---------- images ----------
piece_list = ['pawn', 'queen', 'king', 'knight', 'rook', 'bishop']
IMAGE_EXTS = ('.png', '.jpg', '.jpeg', '.webp')


def get_assets_dir():
    if ASSETS_PATH.strip():
        return os.path.abspath(os.path.expanduser(ASSETS_PATH.strip()))
    try:
        base = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base = os.getcwd()
    return os.path.join(base, 'images')


def normalize(name):
    name = os.path.splitext(name)[0].lower()
    return ''.join(ch for ch in name if ch.isalnum())


def index_images(folder):
    found = {}
    for root, _dirs, files in os.walk(folder):
        for f in files:
            if f.lower().endswith(IMAGE_EXTS):
                found.setdefault(normalize(f), os.path.join(root, f))
    return found


ASSETS_DIR = get_assets_dir()
if not os.path.isdir(ASSETS_DIR):
    print(f'ERROR: the folder does not exist:\n  {ASSETS_DIR}')
    print('Set ASSETS_PATH at the top of the script to your images folder.')
    pygame.quit()
    sys.exit(1)

image_index = index_images(ASSETS_DIR)


def load_image(color, piece, size):
    path = None
    # 1) exact name: color_piece.png (e.g. black_bishop.png)
    for ext in IMAGE_EXTS:
        candidate = os.path.join(ASSETS_DIR, f'{color}_{piece}{ext}')
        if os.path.isfile(candidate):
            path = candidate
            break
    # 2) fallback: flexible search (ignores case, spaces, _ and -)
    if path is None:
        path = image_index.get(normalize(f'{color}{piece}')) or \
            image_index.get(normalize(f'{piece}{color}'))
    if path is None:
        print(
            f'ERROR: could not find the image for "{color} {piece}" in:\n  {ASSETS_DIR}')
        print('Files found there:')
        for p in sorted(image_index.values()):
            print('  ', os.path.basename(p))
        pygame.quit()
        sys.exit(1)
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(img, size)


white_images, small_white_images = [], []
black_images, small_black_images = [], []
for p in piece_list:
    big = (65, 65) if p == 'pawn' else (80, 80)
    white_images.append(load_image('white', p, big))
    small_white_images.append(load_image('white', p, (45, 45)))
    black_images.append(load_image('black', p, big))
    small_black_images.append(load_image('black', p, (45, 45)))


# ---------- drawing ----------
def draw_board():
    for i in range(32):
        column = i % 4
        row = i // 4
        if row % 2 == 0:
            pygame.draw.rect(
                screen, LIGHT, [600 - (column * 200), row * 100, 100, 100])
        else:
            pygame.draw.rect(
                screen, LIGHT, [700 - (column * 200), row * 100, 100, 100])
    pygame.draw.rect(screen, GRAY, [0, 800, WIDTH, 100])
    pygame.draw.rect(screen, GOLD, [0, 800, WIDTH, 100], 5)
    pygame.draw.rect(screen, GOLD, [800, 0, 200, HEIGHT], 5)
    status_text = ['White: Select a Piece to Move!', 'White: Select a Destination!',
                   'Black: Select a Piece to Move!', 'Black: Select a Destination!']
    screen.blit(big_font.render(
        status_text[turn_step], True, BLACK), (20, 825))
    for i in range(9):
        pygame.draw.line(screen, BLACK, (0, 100 * i), (800, 100 * i), 2)
        pygame.draw.line(screen, BLACK, (100 * i, 0), (100 * i, 800), 2)
    screen.blit(medium_font.render('FORFEIT', True, BLACK), (815, 835))


def draw_pieces():
    for i in range(len(white_pieces)):
        index = piece_list.index(white_pieces[i])
        x, y = white_locations[i]
        if white_pieces[i] == 'pawn':
            screen.blit(white_images[index], (x * 100 + 18, y * 100 + 25))
        else:
            screen.blit(white_images[index], (x * 100 + 10, y * 100 + 10))
        if turn_step < 2 and selection == i:
            pygame.draw.rect(
                screen, RED, [x * 100 + 1, y * 100 + 1, 100, 100], 2)

    for i in range(len(black_pieces)):
        index = piece_list.index(black_pieces[i])
        x, y = black_locations[i]
        if black_pieces[i] == 'pawn':
            screen.blit(black_images[index], (x * 100 + 18, y * 100 + 25))
        else:
            screen.blit(black_images[index], (x * 100 + 10, y * 100 + 10))
        if turn_step >= 2 and selection == i:
            pygame.draw.rect(
                screen, BLUE, [x * 100 + 1, y * 100 + 1, 100, 100], 2)


def draw_valid(moves):
    color = RED if turn_step < 2 else BLUE
    for m in moves:
        pygame.draw.circle(
            screen, color, (m[0] * 100 + 50, m[1] * 100 + 50), 6)


def draw_captured():
    for i in range(len(captured_pieces_white)):
        index = piece_list.index(captured_pieces_white[i])
        screen.blit(small_black_images[index], (810, 5 + 45 * i))
    for i in range(len(captured_pieces_black)):
        index = piece_list.index(captured_pieces_black[i])
        screen.blit(small_white_images[index], (900, 5 + 45 * i))


def draw_check():
    if turn_step < 2:
        if 'king' in white_pieces:
            loc = white_locations[white_pieces.index('king')]
            for moves in black_options:
                if loc in moves and counter < 15:
                    pygame.draw.rect(screen, DARK_RED, [
                                     loc[0] * 100 + 1, loc[1] * 100 + 1, 100, 100], 5)
    else:
        if 'king' in black_pieces:
            loc = black_locations[black_pieces.index('king')]
            for moves in white_options:
                if loc in moves and counter < 15:
                    pygame.draw.rect(screen, DARK_BLUE, [
                                     loc[0] * 100 + 1, loc[1] * 100 + 1, 100, 100], 5)


def draw_game_over():
    pygame.draw.rect(screen, BLACK, [200, 200, 420, 80])
    screen.blit(font.render(
        f'{winner} won the game!', True, WHITE), (215, 213))
    screen.blit(font.render('Press ENTER to Restart!', True, WHITE), (215, 245))


# ---------- move generation ----------
def get_lists(color):
    if color == 'white':
        return white_locations, black_locations   # friends, enemies
    return black_locations, white_locations


def in_board(x, y):
    return 0 <= x <= 7 and 0 <= y <= 7


def check_king(position, color):
    friends, _ = get_lists(color)
    moves = []
    for dx, dy in [(1, 0), (1, 1), (1, -1), (-1, 0), (-1, 1), (-1, -1), (0, 1), (0, -1)]:
        t = (position[0] + dx, position[1] + dy)
        if t not in friends and in_board(*t):
            moves.append(t)
    return moves


def check_knight(position, color):
    friends, _ = get_lists(color)
    moves = []
    for dx, dy in [(1, 2), (1, -2), (2, 1), (2, -1), (-1, 2), (-1, -2), (-2, 1), (-2, -1)]:
        t = (position[0] + dx, position[1] + dy)
        if t not in friends and in_board(*t):
            moves.append(t)
    return moves


def slide(position, color, directions):
    friends, enemies = get_lists(color)
    moves = []
    for dx, dy in directions:
        chain = 1
        while True:
            t = (position[0] + chain * dx, position[1] + chain * dy)
            if t in friends or not in_board(*t):
                break
            moves.append(t)
            if t in enemies:
                break
            chain += 1
    return moves


def check_bishop(position, color):
    return slide(position, color, [(1, -1), (-1, -1), (1, 1), (-1, 1)])


def check_rook(position, color):
    return slide(position, color, [(0, 1), (0, -1), (1, 0), (-1, 0)])


def check_queen(position, color):
    return check_bishop(position, color) + check_rook(position, color)


def check_pawn(position, color):
    moves = []
    x, y = position
    occupied = white_locations + black_locations
    if color == 'white':
        if (x, y + 1) not in occupied and y < 7:
            moves.append((x, y + 1))
            if (x, y + 2) not in occupied and y == 1:
                moves.append((x, y + 2))
        for dx in (1, -1):
            if (x + dx, y + 1) in black_locations:
                moves.append((x + dx, y + 1))
    else:
        if (x, y - 1) not in occupied and y > 0:
            moves.append((x, y - 1))
            if (x, y - 2) not in occupied and y == 6:
                moves.append((x, y - 2))
        for dx in (1, -1):
            if (x + dx, y - 1) in white_locations:
                moves.append((x + dx, y - 1))
    return moves


def check_options(pieces, locations, turn):
    funcs = {'pawn': check_pawn, 'rook': check_rook, 'knight': check_knight,
             'bishop': check_bishop, 'queen': check_queen, 'king': check_king}
    return [funcs[pieces[i]](locations[i], turn) for i in range(len(pieces))]


def recompute_options():
    global black_options, white_options
    black_options = check_options(black_pieces, black_locations, 'black')
    white_options = check_options(white_pieces, white_locations, 'white')


def check_valid_moves():
    options_list = white_options if turn_step < 2 else black_options
    if 0 <= selection < len(options_list):
        return options_list[selection]
    return []


recompute_options()

# ---------- main loop ----------
run = True
while run:
    timer.tick(fps)
    counter = counter + 1 if counter < 30 else 0

    screen.fill(DARK)
    draw_board()
    draw_pieces()
    draw_captured()
    draw_check()
    if selection != 100:
        valid_moves = check_valid_moves()
        draw_valid(valid_moves)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
            click_coords = (event.pos[0] // 100, event.pos[1] // 100)

            if turn_step <= 1:  # ---- WHITE ----
                if click_coords in ((8, 8), (9, 8)):
                    winner = 'Black'
                elif click_coords in white_locations:
                    selection = white_locations.index(click_coords)
                    turn_step = 1
                elif click_coords in valid_moves and selection != 100:
                    white_locations[selection] = click_coords
                    if white_pieces[selection] == 'pawn' and click_coords[1] == 7:
                        white_pieces[selection] = 'queen'   # promotion
                    if click_coords in black_locations:
                        bp = black_locations.index(click_coords)
                        captured_pieces_white.append(black_pieces[bp])
                        if black_pieces[bp] == 'king':
                            winner = 'White'
                        black_pieces.pop(bp)
                        black_locations.pop(bp)
                    recompute_options()
                    turn_step = 2
                    selection = 100
                    valid_moves = []

            else:  # ---- BLACK ----
                if click_coords in ((8, 8), (9, 8)):
                    winner = 'White'
                elif click_coords in black_locations:
                    selection = black_locations.index(click_coords)
                    turn_step = 3
                elif click_coords in valid_moves and selection != 100:
                    black_locations[selection] = click_coords
                    if black_pieces[selection] == 'pawn' and click_coords[1] == 0:
                        black_pieces[selection] = 'queen'   # promotion
                    if click_coords in white_locations:
                        wp = white_locations.index(click_coords)
                        captured_pieces_black.append(white_pieces[wp])
                        if white_pieces[wp] == 'king':
                            winner = 'Black'
                        white_pieces.pop(wp)
                        white_locations.pop(wp)
                    recompute_options()
                    turn_step = 0
                    selection = 100
                    valid_moves = []

        if event.type == pygame.KEYDOWN and game_over and event.key == pygame.K_RETURN:
            game_over = False
            winner = ''
            white_pieces = list(START_PIECES)
            white_locations = list(START_WHITE)
            black_pieces = list(START_PIECES)
            black_locations = list(START_BLACK)
            captured_pieces_white = []
            captured_pieces_black = []
            turn_step = 0
            selection = 100
            valid_moves = []
            recompute_options()

    if winner != '':
        game_over = True
        draw_game_over()

    pygame.display.flip()

pygame.quit()
