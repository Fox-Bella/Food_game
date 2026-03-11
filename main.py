import pygame
import random
import sys
import os

def resource_path(relative_path):
    """Возвращает корректный путь к ресурсам после упаковки в .exe"""
    try:
        # PyInstaller создаёт временную папку _MEIPASS при запуске .exe
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


pygame.init()


# Создание окна
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Игра \"Полезный завтрак\"")


# Контроль fps
clock = pygame.time.Clock()
FPS = 60



# Загрузка изображений еды в словарь
images_food_folder = resource_path(os.path.join("assets", "images_food"))
images_food_by_category = {}

if not os.path.exists(images_food_folder):
    print(f"Ошибка: папка не найдена: {images_food_folder}")
    pygame.quit()
    sys.exit()

# Перебираем все подпапки в images_food
for folder in os.listdir(images_food_folder):
    image_path = os.path.join(images_food_folder, folder)
    if os.path.isdir(image_path):
        category_name = folder
        images_list = []

        # Загружаем все изображения из подпапки
        for filename in os.listdir(image_path):
            filepath = os.path.join(image_path, filename)
            try:
                image = pygame.image.load(filepath).convert_alpha()
                images_list.append(image)
            except pygame.error as e:
                print(f"[{category_name}] Не удалось загрузить {filename}: {e}")

        # Сохраняем список изображений словарь
        images_food_by_category[category_name] = images_list



# Загрузки изображений тарелки
images_plate_folder = resource_path(os.path.join("assets", "images_plate"))
plate_skins = []

if os.path.exists(images_plate_folder):
    for filename in sorted(os.listdir(images_plate_folder)):
        filepath = os.path.join(images_plate_folder, filename)
        try:
            image = pygame.image.load(filepath).convert_alpha()
            plate_skins.append(image)
        except pygame.error as e:
            print(f"Не удалось загрузить скину {filename}: {e}")



# Класс падающих продуктов
class FallingFood:
    def __init__(self, image, x, y, speed, category):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = speed
        self.category = category

    def update(self):
        self.rect.y += self.speed

    def is_off_screen(self):
        return self.rect.top > SCREEN_HEIGHT

    def draw(self, surface):
        surface.blit(self.image, self.rect)



# Класс тарелки
class Plate:
    def __init__(self, skins, x, y_bottom):
        self.skins = skins
        self.current_skin_index = 0
        self.image = self.skins[self.current_skin_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = SCREEN_HEIGHT - y_bottom
        self.speed = 8
        self.flash_timer = 0

    def update(self, keys, score):
        if self.flash_timer > 0:
            self.flash_timer -= 1
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed

        old_bottom = self.rect.bottom
        self.update_skin_by_score(score)
        self.rect.bottom = old_bottom

    def update_skin_by_score(self, score):
        if score <= 20:
            new_index = 0
        elif score <= 40:
            new_index = 1
        elif score <= 60:
            new_index = 2
        elif score <= 80:
            new_index = 3
        else:
            new_index = 4

        if new_index != self.current_skin_index:
            self.current_skin_index = new_index
            self.image = self.skins[self.current_skin_index]
            old_center = self.rect.center
            self.rect = self.image.get_rect(center=old_center)
            self.flash_timer = 60

    def draw(self, surface):
        surface.blit(self.image, self.rect)
        if self.flash_timer > 0:
            flash_surf = pygame.Surface(self.rect.size, pygame.SRCALPHA)
            pygame.draw.ellipse(flash_surf, (255, 255, 150), flash_surf.get_rect())
            alpha = int(255 * (self.flash_timer / 60))
            flash_surf.set_alpha(alpha)
            surface.blit(flash_surf, self.rect.topleft)



# Функция отрисовки стартового экрана
def draw_start_screen(surface):
    surface.fill((218, 255, 127))

    title_font = pygame.font.SysFont("Arial", 36, bold=True)
    title_text = title_font.render("Игра «Полезный завтрак»", True, (0, 120, 255))
    title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
    surface.blit(title_text, title_rect)

    rules_font = pygame.font.SysFont("Arial", 24)
    rules = [
        "Эксперты Гарвардской школы общественного здравоохранения ",
        "придумали простое правило для здорового питания:",
        "просто положите на тарелку 50% овощей, 25% белка, и 25% зерновых.",
        "Ваша цель:",
        "- не менее 30 овощей и фруктов,",
        "- не менее 15 мясных и рыбных продуктов,",
        "- не менее 15 зерновых продуктов,",
        "- не менее 15 напитков,",
        "- не больше 10 сладкого и жирного,",
        "Двигайте тарелку стрелками, чтобы ловить еду."
    ]

    y_offset = 120
    for line in rules:
        line_text = rules_font.render(line, True, (0, 0, 0))
        line_rect = line_text.get_rect(left=50, top=y_offset)
        surface.blit(line_text, line_rect)
        y_offset += 32

    # Кнопка "Начать игру"
    button_width = 250
    button_height = 60
    button_x = SCREEN_WIDTH // 2 - button_width // 2
    button_y = SCREEN_HEIGHT - 120

    # Тень кнопки для объёма
    pygame.draw.rect(surface, (127, 146, 255), (button_x + 5, button_y + 5, button_width, button_height),
                     border_radius=15)
    # Основная кнопка
    pygame.draw.rect(surface, (127, 201, 255), (button_x, button_y, button_width, button_height), border_radius=15)

    # Текст кнопки
    button_font = pygame.font.SysFont("Arial", 32, bold=True)
    button_text = button_font.render("Начать игру", True, (255, 255, 255))
    button_rect = button_text.get_rect(center=(SCREEN_WIDTH // 2, button_y + button_height // 2))
    surface.blit(button_text, button_rect)

    # Возвращаем координаты кнопки для проверки клика
    return pygame.Rect(button_x, button_y, button_width, button_height)



# Функция отрисовки финального экрана
def draw_game_over_screen(surface, category_counts):
    surface.fill((218, 255, 127))  # Фон как в игре

    # Проверяем условия Гарвардской тарелки
    veg_fru_total = category_counts['veg'] + category_counts['fru']
    pro_total = category_counts['pro']
    car_total = category_counts['car']
    wat_total = category_counts['wat']
    bad_total = category_counts['bad']

    # Определяем результат
    is_victory = (
            veg_fru_total >= 30 and
            pro_total >= 15 and
            car_total >= 15 and
            wat_total >= 15 and
            bad_total <= 10
    )

    # Заголовок
    title_font = pygame.font.SysFont("Arial", 36, bold=True)
    if is_victory:
        title_text = title_font.render("Победа — ты молодец!", True, (0, 120, 255))
    else:
        title_text = title_font.render("Упс, повтори попытку", True, (0, 120, 255))
    title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
    surface.blit(title_text, title_rect)

    # Статистика с подсветкой ошибок
    stats_font = pygame.font.SysFont("Arial", 24)
    stats = [
        f"Овощи + фрукты: {veg_fru_total} / 30",
        f"Мясо/рыба: {pro_total} / 15",
        f"Злаки: {car_total} / 15",
        f"Напитки: {wat_total} / 15",
        f"Сладкое/жирное: {bad_total} / 10"
    ]

    y_offset = 150
    for line in stats:
        # Красный цвет для невыполненных условий
        color = (0, 0, 0) if ('❌' in line and not is_victory) else (0, 100, 0)
        line_text = stats_font.render(line, True, color)
        line_rect = line_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        surface.blit(line_text, line_rect)
        y_offset += 45

    # Советы при поражении
    if not is_victory:
        tips_font = pygame.font.SysFont("Arial", 24, italic=True)
        tips = []
        if veg_fru_total < 30:
            tips.append(f"- Нужно больше овощей и фруктов! (ещё {30 - veg_fru_total})")
        if pro_total < 15:
            tips.append(f"- Нужно больше мяса и рыбы! (ещё {15 - pro_total})")
        if car_total < 15:
            tips.append(f"- Нужно больше злаков! (ещё {15 - car_total})")
        if wat_total < 15:
            tips.append(f"- Нужно больше напитков! (ещё {15 - wat_total})")
        if bad_total > 10:
            tips.append(f"- Слишком много сладкого! (на {bad_total - 10} больше нормы)")

        y_offset += 20
        for tip in tips:
            tip_text = tips_font.render(tip, True, (150, 0, 0))
            tip_rect = tip_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            surface.blit(tip_text, tip_rect)
            y_offset += 35

    # Кнопка "Попробовать ещё раз"
    button_width = 280
    button_height = 65
    button_x = SCREEN_WIDTH // 2 - button_width // 2
    button_y = SCREEN_HEIGHT - 110

    pygame.draw.rect(surface, (127, 146, 255), (button_x, button_y, button_width, button_height), border_radius=18)
    pygame.draw.rect(surface, (127, 201, 255), (button_x + 4, button_y + 4, button_width - 8, button_height - 8),
                     border_radius=15)

    button_font = pygame.font.SysFont("Arial", 30, bold=True)
    button_text = button_font.render("Повторить", True, (255, 255, 255))
    button_rect = button_text.get_rect(center=(SCREEN_WIDTH // 2, button_y + button_height // 2))
    surface.blit(button_text, button_rect)

    return pygame.Rect(button_x, button_y, button_width, button_height), is_victory


# Создание тарелки и игровых переменных
plate = Plate(plate_skins, SCREEN_WIDTH//2, 10)
falling_food = []
SPAWN_INTERVAL = 800
last_spawn_time = pygame.time.get_ticks()
last_spawn_x = None
MIN_SPAWN_DISTANCE = 50
score = 0
# Счётчики пойманной еды по категориям
category_counts = {
    "fru": 0,  # фрукты
    "veg": 0,  # овощи
    "pro": 0,  # мясные продукты
    "car": 0,  # злаки
    "wat": 0,  # напитки
    "bad": 0   # сладкое и жирное
}
# Словарь для отображения названий категорий на русском
category_names = {
    "fru": "фруктов",
    "veg": "овощей",
    "pro": "мясных продуктов",
    "car": "злаков",
    "wat": "напитков",
    "bad": "сладкого и жирного"
}

font = pygame.font.SysFont("Arial", 36)
game_state = "start_screen"
game_over = False

# Основной игровой цикл
game_playing = True
while game_playing:

    # Обработка событий — ЕДИНЫЙ БЛОК ДЛЯ ВСЕХ ЭКРАНОВ
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_playing = False

        # Стартовый экран: клик по кнопке "Начать игру"
        if event.type == pygame.MOUSEBUTTONDOWN and game_state == "start_screen":
            mouse_pos = pygame.mouse.get_pos()
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 125, SCREEN_HEIGHT - 120, 250, 60)
            if button_rect.collidepoint(mouse_pos):
                game_state = "playing"

        # Финальный экран: клик по кнопке "Попробовать ещё раз"
        if event.type == pygame.MOUSEBUTTONDOWN and game_state == "game_over":
            # Получаем прямоугольник кнопки (координаты такие же, как при отрисовке)
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 140, SCREEN_HEIGHT - 110, 280, 65)
            if button_rect.collidepoint(event.pos):
                # Сброс игры
                score = 0
                category_counts = {k: 0 for k in category_counts}
                falling_food.clear()
                plate = Plate(plate_skins, SCREEN_WIDTH // 2, 10)
                game_over = False
                game_state = "playing"

        # ESC всегда выходит из игры
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            game_playing = False

    # Стартовый экран
    if game_state == "start_screen":
        draw_start_screen(screen)
        pygame.display.flip()
        clock.tick(FPS)
        continue

    # Финальный экран
    if game_state == "game_over":
        draw_game_over_screen(screen, category_counts)
        pygame.display.flip()
        clock.tick(FPS)
        continue



# Игровой режим
    keys = pygame.key.get_pressed()

    # Спавн продуктов
    current_time = pygame.time.get_ticks()
    if current_time - last_spawn_time > SPAWN_INTERVAL:
        category = random.choice(list(images_food_by_category.keys()))
        image = random.choice(images_food_by_category[category])

        # Генерация позиции новой еды не рядом со старой
        max_attempts = 10
        attempt = 0
        x = random.randint(0, SCREEN_WIDTH - image.get_width())
        while attempt < max_attempts and last_spawn_x is not None:
            if abs(x - last_spawn_x) >= MIN_SPAWN_DISTANCE:
                break
            x = random.randint(0, SCREEN_WIDTH - image.get_width())
            attempt += 1

        speed = random.randint(3, 6)
        falling_food.append(FallingFood(image, x, -image.get_height(), speed, category))
        last_spawn_x = x
        last_spawn_time = current_time


    # Обновление состояний
    plate.update(keys, score)

    for food in falling_food[:]:
        food.update()

        if food.rect.colliderect(plate.rect):
            falling_food.remove(food)
            score += 1
            category_counts[food.category] += 1
            # Проверка завершения игры
            if score >= 100:
                game_state = "game_over"
            continue

        if food.is_off_screen():
            falling_food.remove(food)


    # Отрисовка игрового экрана с элементами
    screen.fill((218, 255, 127)) # Фон экрана

    for product in falling_food:
        product.draw(screen)

    plate.draw(screen)

    # Статистика
    stats_line1 = (f"🍎 {category_counts['fru']} | 🥕 {category_counts['veg']} | 🥩 {category_counts['pro']} | "
                   f"🌾 {category_counts['car']} | 💧 {category_counts['wat']} | 🍰 {category_counts['bad']} | 📊 {score}")
    try:
        stats_font = pygame.font.SysFont("segoeui emoji", 20)
    except:
        stats_font = pygame.font.SysFont("Arial", 20)

    stats_text1 = stats_font.render(stats_line1, True, (0, 0, 0))
    stats_rect = stats_text1.get_rect()
    stats_rect.centerx = SCREEN_WIDTH // 2
    stats_rect.top = 20
    screen.blit(stats_text1, stats_rect)

    pygame.display.flip()
    clock.tick(FPS)



# Завершение игры
pygame.quit()
sys.exit()