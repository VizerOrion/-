import arcade
import random
import math
from enum import Enum

# Константы
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Zombie Shooter"
SPRITE_SCALING = 0.5


class Difficulty(Enum):
    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"


class GameState(Enum):
    MAIN_MENU = "main_menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    VICTORY = "victory"


class Location(Enum):
    FOREST = "forest"
    CITY = "city"
    GRAVEYARD = "graveyard"
    LABORATORY = "laboratory"


class MouseState(Enum):
    """Состояния мыши"""
    PATROLLING = "patrolling"
    CHASING = "chasing"
    ATTACKING = "attacking"
    RETREATING = "retreating"
    SEARCHING = "searching"
    DEAD = "dead"


class EnemyMouseDifficultySettings:
    """Настройки сложности для мышей"""

    def __init__(self):
        # Групповые настройки
        self.group_formation_radius = 3.0
        self.max_group_size = 4
        self.min_group_size = 2
        self.follow_leader_strength = 1.5
        self.follow_leader_distance = 1.2
        self.max_group_distance = 4.0

        # Настройки движения
        self.patrol_speed = 1.5
        self.attack_speed = 4.0
        self.retreat_speed = 3.5
        self.point_reach_distance = 0.3
        self.rotation_speed = 15.0

        # Настройки патрулирования
        self.wait_time_at_point = 1.0

        # Настройки атаки
        self.attack_range = 0.5
        self.attack_damage = 10
        self.attack_cooldown = 1.2
        self.group_attack_delay = 0.2
        self.min_attack_distance = 1.0

        # Настройки обнаружения
        self.detection_radius = 6.0
        self.close_detection_radius = 2.0
        self.detection_angle = 120  # градусы
        self.check_frequency = 0.3


class LocationSettings:
    """Настройки для разных локаций"""

    def __init__(self, location_type):
        self.location_type = location_type
        self.setup_location_settings()

    def setup_location_settings(self):
        """Установка настроек в зависимости от локации"""
        if self.location_type == Location.FOREST:
            self.background_color = arcade.color.DARK_GREEN
            self.wall_color = arcade.color.BROWN
            self.ground_texture = ":resources:images/tiles/grass.png"
            self.enemy_count_multiplier = 1.2
            self.spawn_rate_multiplier = 1.0
            self.description = "Лес - много укрытий, враги появляются часто"

        elif self.location_type == Location.CITY:
            self.background_color = arcade.color.GRAY
            self.wall_color = arcade.color.DARK_GRAY
            self.ground_texture = ":resources:images/tiles/concrete.png"
            self.enemy_count_multiplier = 1.5
            self.spawn_rate_multiplier = 1.3
            self.description = "Город - открытая местность, много врагов"

        elif self.location_type == Location.GRAVEYARD:
            self.background_color = arcade.color.DARK_SLATE_GRAY
            self.wall_color = arcade.color.DARK_SLATE_BLUE
            self.ground_texture = ":resources:images/tiles/stone.png"
            self.enemy_count_multiplier = 1.8
            self.spawn_rate_multiplier = 1.5
            self.description = "Кладбище - враги сильнее и появляются чаще"

        elif self.location_type == Location.LABORATORY:
            self.background_color = arcade.color.DARK_BLUE
            self.wall_color = arcade.color.BLUE_GRAY
            self.ground_texture = ":resources:images/tiles/metal.png"
            self.enemy_count_multiplier = 2.0
            self.spawn_rate_multiplier = 1.8
            self.description = "Лаборатория - экстремальная сложность, для опытных игроков"


class MainMenuView(arcade.View):
    """Класс для главного меню"""

    def __init__(self):
        super().__init__()
        arcade.set_background_color(arcade.color.DARK_SLATE_GRAY)

        # Создаем текст меню с использованием Text объектов для производительности
        self.title = arcade.Text(
            "ZOMBIE SHOOTER",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.8,
            arcade.color.RED,
            48,
            anchor_x="center",
            anchor_y="center",
            bold=True
        )

        # Создаем тексты для кнопок
        self.start_game_text = arcade.Text(
            "Начать игру",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.6,
            arcade.color.WHITE,
            24,
            anchor_x="center",
            anchor_y="center"
        )

        self.location_text = arcade.Text(
            "Локация: FOREST",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.5,
            arcade.color.GREEN,
            20,
            anchor_x="center",
            anchor_y="center"
        )

        self.location_desc_text = arcade.Text(
            "Лес - много укрытий, враги появляются часто",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.45,
            arcade.color.LIGHT_GRAY,
            14,
            anchor_x="center",
            anchor_y="center"
        )

        self.change_location_text = arcade.Text(
            "Смена локации",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.4,
            arcade.color.WHITE,
            18,
            anchor_x="center",
            anchor_y="center"
        )

        self.difficulty_text = arcade.Text(
            "Сложность: NORMAL",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.32,
            arcade.color.YELLOW,
            20,
            anchor_x="center",
            anchor_y="center"
        )

        self.change_difficulty_text = arcade.Text(
            "Смена сложности",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.25,
            arcade.color.WHITE,
            18,
            anchor_x="center",
            anchor_y="center"
        )

        self.exit_text = arcade.Text(
            "Выход",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT * 0.1,
            arcade.color.WHITE,
            18,
            anchor_x="center",
            anchor_y="center"
        )

        self.difficulty = Difficulty.NORMAL
        self.location = Location.FOREST

    def on_draw(self):
        """Отрисовка меню"""
        self.clear()

        # Отрисовка фона
        arcade.draw_lrbt_rectangle_filled(
            0, SCREEN_WIDTH, 0, SCREEN_HEIGHT,
            arcade.color.DARK_SLATE_GRAY
        )

        # Отрисовка заголовка
        self.title.draw()

        # Отрисовка кнопок
        # Начать игру
        arcade.draw_lbwh_rectangle_filled(
            SCREEN_WIDTH // 2 - 150,
            SCREEN_HEIGHT * 0.6 - 25,
            300, 50,
            arcade.color.DARK_GREEN
        )
        self.start_game_text.draw()

        # Локация
        self.location_text.text = f"Локация: {self.location.value.upper()}"
        self.location_text.color = self.get_location_color()
        self.location_text.draw()

        # Описание локации
        location_settings = LocationSettings(self.location)
        self.location_desc_text.text = location_settings.description
        self.location_desc_text.draw()

        arcade.draw_lbwh_rectangle_filled(
            SCREEN_WIDTH // 2 - 100,
            SCREEN_HEIGHT * 0.4 - 20,
            200, 40,
            arcade.color.DARK_BLUE
        )
        self.change_location_text.draw()

        # Сложность
        self.difficulty_text.text = f"Сложность: {self.difficulty.value.upper()}"
        self.difficulty_text.color = self.get_difficulty_color()
        self.difficulty_text.draw()

        arcade.draw_lbwh_rectangle_filled(
            SCREEN_WIDTH // 2 - 100,
            SCREEN_HEIGHT * 0.25 - 20,
            200, 40,
            arcade.color.PURPLE  # Исправлено с DARK_PURPLE на PURPLE
        )
        self.change_difficulty_text.draw()

        # Выход
        arcade.draw_lbwh_rectangle_filled(
            SCREEN_WIDTH // 2 - 100,
            SCREEN_HEIGHT * 0.1 - 20,
            200, 40,
            arcade.color.DARK_RED
        )
        self.exit_text.draw()

    def get_difficulty_color(self):
        """Получение цвета для сложности"""
        if self.difficulty == Difficulty.EASY:
            return arcade.color.GREEN
        elif self.difficulty == Difficulty.NORMAL:
            return arcade.color.YELLOW
        elif self.difficulty == Difficulty.HARD:
            return arcade.color.RED
        return arcade.color.WHITE

    def get_location_color(self):
        """Получение цвета для локации"""
        if self.location == Location.FOREST:
            return arcade.color.GREEN
        elif self.location == Location.CITY:
            return arcade.color.GRAY
        elif self.location == Location.GRAVEYARD:
            return arcade.color.PURPLE
        elif self.location == Location.LABORATORY:
            return arcade.color.BLUE
        return arcade.color.WHITE

    def on_mouse_press(self, x, y, button, modifiers):
        """Обработка кликов мыши"""
        # Кнопка "Начать игру"
        if (SCREEN_WIDTH // 2 - 150 < x < SCREEN_WIDTH // 2 + 150 and
                SCREEN_HEIGHT * 0.6 - 25 < y < SCREEN_HEIGHT * 0.6 + 25):
            game_view = GameView(self.difficulty, self.location)
            self.window.show_view(game_view)

        # Кнопка смены локации
        elif (SCREEN_WIDTH // 2 - 100 < x < SCREEN_WIDTH // 2 + 100 and
              SCREEN_HEIGHT * 0.4 - 20 < y < SCREEN_HEIGHT * 0.4 + 20):
            # Циклическая смена локации
            locations = list(Location)
            current_index = locations.index(self.location)
            next_index = (current_index + 1) % len(locations)
            self.location = locations[next_index]

        # Кнопка смены сложности
        elif (SCREEN_WIDTH // 2 - 100 < x < SCREEN_WIDTH // 2 + 100 and
              SCREEN_HEIGHT * 0.25 - 20 < y < SCREEN_HEIGHT * 0.25 + 20):
            # Циклическая смена сложности
            difficulties = list(Difficulty)
            current_index = difficulties.index(self.difficulty)
            next_index = (current_index + 1) % len(difficulties)
            self.difficulty = difficulties[next_index]

        # Кнопка выхода
        elif (SCREEN_WIDTH // 2 - 100 < x < SCREEN_WIDTH // 2 + 100 and
              SCREEN_HEIGHT * 0.1 - 20 < y < SCREEN_HEIGHT * 0.1 + 20):
            arcade.exit()


class Player(arcade.Sprite):
    """Класс игрока с анимацией"""

    def __init__(self, difficulty, location):
        # Загружаем текстуры для анимации
        self.idle_textures = []
        self.walk_textures = []

        # Загружаем текстуры для анимации idle
        self.idle_textures.append(
            arcade.load_texture(":resources:images/animated_characters/female_person/femalePerson_idle.png")
        )

        # Загружаем текстуры для анимации ходьбы
        for i in range(8):  # Обычно 8 кадров для ходьбы
            try:
                texture = arcade.load_texture(
                    f":resources:images/animated_characters/female_person/femalePerson_walk{i}.png"
                )
                self.walk_textures.append(texture)
            except:
                # Если текстура не найдена, пропускаем
                continue

        # Если текстуры не загрузились, используем простые
        if not self.walk_textures:
            for i in range(4):
                texture = arcade.load_texture(
                    ":resources:images/animated_characters/female_person/femalePerson_idle.png")
                self.walk_textures.append(texture)

        # Инициализируем спрайт с первой текстурой
        super().__init__()
        self.texture = self.idle_textures[0]
        self.scale = SPRITE_SCALING

        self.difficulty = difficulty
        self.location = location
        self.health = 100
        self.max_health = 100
        self.speed = 5
        self.bullet_list = arcade.SpriteList()
        self.shoot_cooldown = 0
        self.score = 0

        # Анимационные переменные
        self.current_texture = 0
        self.walk_animation_timer = 0
        self.is_moving = False
        self.facing_right = True  # Направление взгляда

        # Настройки в зависимости от сложности
        self.set_difficulty_settings()

        self.center_x = SCREEN_WIDTH // 2
        self.center_y = SCREEN_HEIGHT // 2

    def set_difficulty_settings(self):
        """Установка настроек в зависимости от сложности"""
        if self.difficulty == Difficulty.EASY:
            self.max_health = 120
            self.health = 120
            self.speed = 5
            print(f"Установлена ЛЕГКАЯ сложность: скорость={self.speed}, здоровье={self.max_health}")
        elif self.difficulty == Difficulty.NORMAL:
            self.max_health = 100
            self.health = 100
            self.speed = 4
            print(f"Установлена НОРМАЛЬНАЯ сложность: скорость={self.speed}, здоровье={self.max_health}")
        elif self.difficulty == Difficulty.HARD:
            self.max_health = 80
            self.health = 80
            self.speed = 3.5
            print(f"Установлена СЛОЖНАЯ сложность: скорость={self.speed}, здоровье={self.max_health}")

    def update(self, delta_time: float = 1 / 60):
        """Обновление состояния игрока"""
        # Сохраняем старую позицию для отладки
        old_x, old_y = self.center_x, self.center_y

        # Обновляем анимацию
        self.update_animation(delta_time)

        # Обработка перезарядки выстрела
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Двигаем игрока через базовый метод update
        super().update()

        # Отладочный вывод движения
        if old_x != self.center_x or old_y != self.center_y:
            print(f"Игрок переместился с ({old_x:.1f}, {old_y:.1f}) на ({self.center_x:.1f}, {self.center_y:.1f})")

        # Обновление пуль
        self.bullet_list.update(delta_time)

        # Удаление пуль за пределами экрана
        for bullet in self.bullet_list:
            if (bullet.center_y > SCREEN_HEIGHT + 100 or bullet.center_y < -100 or
                    bullet.center_x < -100 or bullet.center_x > SCREEN_WIDTH + 100):
                bullet.remove_from_sprite_lists()

    def update_animation(self, delta_time):
        """Обновление анимации игрока"""
        # Определяем, двигается ли игрок
        self.is_moving = abs(self.change_x) > 0.1 or abs(self.change_y) > 0.1

        # Обновляем направление взгляда
        if self.change_x > 0.1:  # Движение вправо
            self.facing_right = True
        elif self.change_x < -0.1:  # Движение влево
            self.facing_right = False

        # Если игрок движется, играем анимацию ходьбы
        if self.is_moving:
            self.walk_animation_timer += delta_time * 10  # Скорость анимации

            # Меняем кадры анимации
            if self.walk_animation_timer >= 1:
                self.current_texture += 1
                if self.current_texture >= len(self.walk_textures):
                    self.current_texture = 0
                self.walk_animation_timer = 0

            # Устанавливаем текущую текстуру с учетом направления
            current_texture = self.walk_textures[self.current_texture]
        else:
            # Если стоит, показываем idle анимацию
            current_texture = self.idle_textures[0]
            self.current_texture = 0
            self.walk_animation_timer = 0

        # Применяем текстуру с учетом направления
        if self.facing_right:
            self.texture = current_texture
        else:
            # Отзеркаливаем текстуру для движения влево
            self.texture = current_texture.flip_horizontally()

    def shoot(self, target_x, target_y):
        """Выстрел в направлении мыши"""
        if self.shoot_cooldown <= 0:
            # Определяем направление выстрела
            if target_x > self.center_x:
                # Стреляем вправо
                self.facing_right = True
            else:
                # Стреляем влево
                self.facing_right = False

            # Обновляем текстуру после изменения направления
            current_texture = self.idle_textures[0]
            if not self.facing_right:
                current_texture = current_texture.flip_horizontally()
            self.texture = current_texture

            # Создание пули
            bullet = Bullet()
            bullet.center_x = self.center_x
            bullet.center_y = self.center_y

            # Расчет направления к цели
            dx = target_x - self.center_x
            dy = target_y - self.center_y
            angle = math.atan2(dy, dx)

            # Устанавливаем правильное направление пули
            bullet.change_x = math.cos(angle) * 15
            bullet.change_y = math.sin(angle) * 15

            # Поворачиваем пулю в направлении выстрела
            bullet.angle = math.degrees(angle) - 90

            self.bullet_list.append(bullet)
            self.shoot_cooldown = 10  # Задержка между выстрелами
            return True
        return False


class Bullet(arcade.Sprite):
    """Класс пули"""

    def __init__(self):
        super().__init__(":resources:images/space_shooter/laserBlue01.png", 0.3)
        self.damage = 10

    def update(self, delta_time: float = 1 / 60):
        """Обновление пули - она просто движется"""
        # Двигаем пулю через базовый метод update
        super().update()


class Enemy(arcade.Sprite):
    """Класс врага (зомби) с анимацией"""

    def __init__(self, player, difficulty, location):
        # Загружаем текстуры для анимации зомби
        self.idle_textures = []
        self.walk_textures = []

        # Загружаем текстуры для анимации idle зомби
        self.idle_textures.append(
            arcade.load_texture(":resources:images/animated_characters/zombie/zombie_idle.png")
        )

        # Загружаем текстуры для анимации ходьбы зомби
        for i in range(8):  # Обычно 8 кадров для ходьбы зомби
            try:
                texture = arcade.load_texture(
                    f":resources:images/animated_characters/zombie/zombie_walk{i}.png"
                )
                self.walk_textures.append(texture)
            except:
                # Если текстура не найдена, пропускаем
                continue

        # Если текстуры не загрузились, используем простые
        if not self.walk_textures:
            for i in range(4):
                texture = arcade.load_texture(":resources:images/animated_characters/zombie/zombie_idle.png")
                self.walk_textures.append(texture)

        # Инициализируем спрайт с первой текстурой
        super().__init__()
        self.texture = self.idle_textures[0]
        self.scale = SPRITE_SCALING

        self.player = player
        self.difficulty = difficulty
        self.location = location
        self.health = 50
        self.speed = 2
        self.damage = 10

        # Анимационные переменные
        self.current_texture = 0
        self.walk_animation_timer = 0
        self.is_moving = False
        self.facing_right = True  # Направление взгляда

        # Настройки в зависимости от сложности и локации
        self.set_enemy_settings()

        # Случайная позиция за пределами экрана
        side = random.randint(0, 3)
        if side == 0:  # Сверху
            self.center_x = random.randint(0, SCREEN_WIDTH)
            self.center_y = SCREEN_HEIGHT + 50
        elif side == 1:  # Справа
            self.center_x = SCREEN_WIDTH + 50
            self.center_y = random.randint(0, SCREEN_HEIGHT)
        elif side == 2:  # Снизу
            self.center_x = random.randint(0, SCREEN_WIDTH)
            self.center_y = -50
        else:  # Слева
            self.center_x = -50
            self.center_y = random.randint(0, SCREEN_HEIGHT)

    def set_enemy_settings(self):
        """Установка настроек врага в зависимости от сложности и локации"""
        location_settings = LocationSettings(self.location)

        # Базовые настройки по сложности
        if self.difficulty == Difficulty.EASY:
            self.health = 40
            self.speed = 1.8
            self.damage = 8
        elif self.difficulty == Difficulty.NORMAL:
            self.health = 50
            self.speed = 2
            self.damage = 10
        elif self.difficulty == Difficulty.HARD:
            self.health = 60
            self.speed = 2.3
            self.damage = 12

        # Модификаторы от локации
        if self.location == Location.FOREST:
            # В лесу враги немного быстрее
            self.speed *= 1.1
        elif self.location == Location.CITY:
            # В городе враги выносливее
            self.health = int(self.health * 1.2)
        elif self.location == Location.GRAVEYARD:
            # На кладбище враги сильнее
            self.damage = int(self.damage * 1.3)
            self.health = int(self.health * 1.3)
        elif self.location == Location.LABORATORY:
            # В лаборатории враги самые сильные
            self.damage = int(self.damage * 1.5)
            self.health = int(self.health * 1.5)
            self.speed *= 1.2

    def update(self, delta_time: float = 1 / 60):
        """Движение к игроку"""
        dx = self.player.center_x - self.center_x
        dy = self.player.center_y - self.center_y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        # Определяем направление движения
        if distance > 0:
            self.change_x = (dx / distance) * self.speed
            self.change_y = (dy / distance) * self.speed

            # Обновляем направление взгляда
            if self.change_x > 0.1:  # Движение вправо
                self.facing_right = True
            elif self.change_x < -0.1:  # Движение влево
                self.facing_right = False

        # Обновляем анимацию
        self.update_animation(delta_time)

        # Двигаем врага через базовый метод update
        super().update()

        # Проверка столкновения с игроком
        if arcade.check_for_collision(self, self.player):
            self.player.health -= self.damage
            self.remove_from_sprite_lists()
            print(f"Игрок получил урон {self.damage}. Осталось здоровья: {self.player.health}")
            return True
        return False

    def update_animation(self, delta_time):
        """Обновление анимации зомби"""
        # Определяем, двигается ли зомби
        self.is_moving = abs(self.change_x) > 0.1 or abs(self.change_y) > 0.1

        # Если зомби движется, играем анимацию ходьбы
        if self.is_moving:
            self.walk_animation_timer += delta_time * 8  # Скорость анимации зомби

            # Меняем кадры анимации
            if self.walk_animation_timer >= 1:
                self.current_texture += 1
                if self.current_texture >= len(self.walk_textures):
                    self.current_texture = 0
                self.walk_animation_timer = 0

            # Устанавливаем текущую текстуру с учетом направления
            current_texture = self.walk_textures[self.current_texture]
        else:
            # Если стоит, показываем idle анимацию
            current_texture = self.idle_textures[0]
            self.current_texture = 0
            self.walk_animation_timer = 0

        # Применяем текстуру с учетом направления
        if self.facing_right:
            self.texture = current_texture
        else:
            # Отзеркаливаем текстуру для движения влево
            self.texture = current_texture.flip_horizontally()


class EnemyMouse(arcade.Sprite):
    """Класс врага-мыши с групповым поведением"""

    # Список всех мышей для группового поведения
    all_mice = []

    def __init__(self, player, difficulty, location):
        super().__init__(":resources:images/enemies/mouse.png", SPRITE_SCALING * 0.8)

        self.player = player
        self.difficulty = difficulty
        self.location = location
        self.state = MouseState.PATROLLING

        # Групповое поведение
        self.group = []  # Текущая группа мышей
        self.is_group_leader = False
        self.group_leader = None
        self.group_formation_index = -1

        # Патрулирование
        self.patrol_points = []
        self.current_patrol_index = 0
        self.is_waiting = False
        self.wait_timer = 0

        # Атака
        self.can_attack = True
        self.attack_cooldown_timer = 0
        self.is_attacking = False
        self.has_attacked = False

        # Обнаружение
        self.player_visible = False
        self.time_since_last_seen = 0
        self.last_known_player_position = (0, 0)

        # Движение
        self.movement_direction = (0, 0)
        self.desired_direction = (0, 0)

        # Настройки сложности
        self.settings = self._get_difficulty_settings()

        # Параметры мыши
        self.health = 30
        self.damage = self.settings.attack_damage
        self.speed = self.settings.patrol_speed

        # Дополнительные параметры
        self.attack_timer = 0
        self.group_attack_timer = 0
        self.formation_offset = (
            random.uniform(-0.3, 0.3),
            random.uniform(-0.3, 0.3)
        )

        # Настройки в зависимости от локации
        self.set_mouse_location_settings()

        # Добавляем в общий список
        EnemyMouse.all_mice.append(self)

    def set_mouse_location_settings(self):
        """Настройка мыши в зависимости от локации"""
        if self.location == Location.FOREST:
            # В лесу мыши более скрытные
            self.settings.detection_radius *= 1.2
        elif self.location == Location.CITY:
            # В городе мыши быстрее
            self.speed *= 1.2
        elif self.location == Location.GRAVEYARD:
            # На кладбище мыши сильнее
            self.health = int(self.health * 1.3)
            self.damage = int(self.damage * 1.3)
        elif self.location == Location.LABORATORY:
            # В лаборатории мыши самые опасные
            self.health = int(self.health * 1.5)
            self.damage = int(self.damage * 1.5)
            self.speed *= 1.3

    def _get_difficulty_settings(self):
        """Получение настроек в зависимости от сложности"""
        settings = EnemyMouseDifficultySettings()

        if self.difficulty == Difficulty.EASY:
            settings.group_formation_radius = 2.5
            settings.max_group_size = 3
            settings.min_group_size = 1
            settings.follow_leader_strength = 1.2
            settings.follow_leader_distance = 1.5
            settings.patrol_speed = 1.2
            settings.attack_speed = 3.5
            settings.retreat_speed = 3.0
            settings.attack_damage = 8
            settings.attack_cooldown = 1.5
            settings.detection_radius = 5.0
        elif self.difficulty == Difficulty.NORMAL:
            # Используем значения по умолчанию
            pass
        elif self.difficulty == Difficulty.HARD:
            settings.group_formation_radius = 3.5
            settings.max_group_size = 5
            settings.min_group_size = 3
            settings.follow_leader_strength = 1.8
            settings.follow_leader_distance = 1.0
            settings.patrol_speed = 1.8
            settings.attack_speed = 4.5
            settings.retreat_speed = 4.0
            settings.attack_damage = 12
            settings.attack_cooldown = 1.0
            settings.detection_radius = 7.0

        return settings

    def update(self, delta_time: float = 1 / 60):
        """Обновление состояния мыши"""
        if self.state == MouseState.DEAD:
            return

        self.update_timers(delta_time)
        self.update_movement(delta_time)
        self.update_group_behavior()
        self.check_attack()

    def update_timers(self, delta_time):
        """Обновление таймеров"""
        # Кулдаун атаки
        if not self.can_attack:
            self.attack_cooldown_timer += delta_time
            if self.attack_cooldown_timer >= self.settings.attack_cooldown:
                self.can_attack = True
                self.attack_cooldown_timer = 0
                self.has_attacked = False

        # Таймер ожидания на точке
        if self.is_waiting:
            self.wait_timer += delta_time
            if self.wait_timer >= self.settings.wait_time_at_point:
                self.is_waiting = False
                self.wait_timer = 0
                self.move_to_next_patrol_point()

    def update_movement(self, delta_time):
        """Обновление движения мыши"""
        if self.state == MouseState.DEAD:
            self.change_x = 0
            self.change_y = 0
            return

        # Определяем направление движения в зависимости от состояния
        target_x, target_y = self.get_movement_target()

        if target_x is not None and target_y is not None:
            dx = target_x - self.center_x
            dy = target_y - self.center_y
            distance = math.sqrt(dx ** 2 + dy ** 2)

            if distance > 0:
                self.desired_direction = (dx / distance, dy / distance)

                # Устанавливаем скорость в зависимости от состояния
                speed = self.get_current_speed()
                self.change_x = self.desired_direction[0] * speed
                self.change_y = self.desired_direction[1] * speed

                # Поворачиваем мышь в направлении движения
                if self.change_x != 0 or self.change_y != 0:
                    target_angle = math.degrees(math.atan2(self.change_y, self.change_x)) - 90
                    angle_diff = target_angle - self.angle

                    # Нормализуем разницу углов
                    if angle_diff > 180:
                        angle_diff -= 360
                    elif angle_diff < -180:
                        angle_diff += 360

                    # Плавный поворот
                    self.angle += angle_diff * self.settings.rotation_speed * delta_time
            else:
                self.change_x = 0
                self.change_y = 0
        else:
            self.change_x = 0
            self.change_y = 0

        # Вызываем родительский update для перемещения
        super().update(delta_time)

    def get_movement_target(self):
        """Получение цели движения в зависимости от состояния"""
        if self.state == MouseState.PATROLLING:
            return self.get_patrol_target()
        elif self.state == MouseState.CHASING:
            return self.get_chase_target()
        elif self.state == MouseState.ATTACKING:
            return self.get_attack_target()
        elif self.state == MouseState.RETREATING:
            return self.get_retreat_target()
        elif self.state == MouseState.SEARCHING:
            return self.get_search_target()

        return None, None

    def get_patrol_target(self):
        """Цель для патрулирования"""
        if not self.patrol_points:
            # Если точек патрулирования нет, просто стоим на месте
            return None, None

        if self.is_waiting:
            return None, None

        target = self.patrol_points[self.current_patrol_index]

        # Проверяем достижение точки
        dx = target[0] - self.center_x
        dy = target[1] - self.center_y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance <= self.settings.point_reach_distance:
            self.is_waiting = True
            return None, None

        return target

    def get_chase_target(self):
        """Цель для преследования"""
        if not self.player:
            return None, None

        return self.player.center_x, self.player.center_y

    def get_attack_target(self):
        """Цель для атаки"""
        if not self.player:
            return None, None

        return self.player.center_x, self.player.center_y

    def get_retreat_target(self):
        """Цель для отступления"""
        if not self.patrol_points:
            return None, None

        # Отступаем к ближайшей точке патрулирования
        closest_point = None
        min_distance = float('inf')

        for point in self.patrol_points:
            dx = point[0] - self.center_x
            dy = point[1] - self.center_y
            distance = math.sqrt(dx ** 2 + dy ** 2)

            if distance < min_distance:
                min_distance = distance
                closest_point = point

        if closest_point and min_distance <= self.settings.point_reach_distance:
            self.return_to_patrol()
            return None, None

        return closest_point

    def get_search_target(self):
        """Цель для поиска"""
        return self.last_known_player_position

    def get_current_speed(self):
        """Получение текущей скорости в зависимости от состояния"""
        if self.state == MouseState.PATROLLING:
            return self.settings.patrol_speed
        elif self.state == MouseState.CHASING:
            return self.settings.attack_speed
        elif self.state == MouseState.ATTACKING:
            return self.settings.attack_speed * 0.7
        elif self.state == MouseState.RETREATING:
            return self.settings.retreat_speed
        elif self.state == MouseState.SEARCHING:
            return self.settings.patrol_speed * 0.8

        return self.settings.patrol_speed

    def move_to_next_patrol_point(self):
        """Переход к следующей точке патрулирования"""
        if not self.patrol_points:
            return

        self.current_patrol_index = (self.current_patrol_index + 1) % len(self.patrol_points)

    def start_chasing(self):
        """Начало преследования"""
        if self.state == MouseState.CHASING:
            return

        self.state = MouseState.CHASING
        self.is_attacking = False
        self.has_attacked = False
        self.attack_timer = 0

        # Если мы лидер группы, сообщаем группе о начале преследования
        if self.is_group_leader:
            for mouse in self.group:
                if mouse != self:
                    mouse.start_chasing()

    def start_attack(self):
        """Начало атаки"""
        if not self.can_attack or self.is_attacking or self.has_attacked:
            return

        self.state = MouseState.ATTACKING
        self.is_attacking = True
        self.can_attack = False
        self.attack_timer = 0

        # Запускаем последовательность атаки
        self.attack_sequence()

        # Если мы лидер группы, запускаем атаку группы с задержкой
        if self.is_group_leader:
            for i, mouse in enumerate(self.group):
                if mouse != self:
                    mouse.delayed_attack(i * self.settings.group_attack_delay)

    def attack_sequence(self):
        """Последовательность атаки"""
        if not self.player:
            return

        # Проверяем дистанцию для атаки
        dx = self.player.center_x - self.center_x
        dy = self.player.center_y - self.center_y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance <= self.settings.attack_range:
            # Наносим урон игроку
            self.player.health -= self.damage
            print(f"Мышь атаковала игрока! Урон: {self.damage}, здоровье игрока: {self.player.health}")

            # Завершаем атаку
            self.is_attacking = False
            self.has_attacked = True

    def delayed_attack(self, delay):
        """Отложенная атака для членов группы"""
        # В реальной реализации здесь была бы корутина,
        # но для простоты используем таймер
        self.group_attack_timer = delay

    def start_retreat(self):
        """Начало отступления"""
        if self.state == MouseState.RETREATING:
            return

        self.state = MouseState.RETREATING

        # Если мы лидер группы, сообщаем группе об отступлении
        if self.is_group_leader:
            for mouse in self.group:
                if mouse != self:
                    mouse.start_retreat()

    def start_searching(self):
        """Начало поиска"""
        self.state = MouseState.SEARCHING

    def return_to_patrol(self):
        """Возврат к патрулированию"""
        self.state = MouseState.PATROLLING
        self.is_waiting = False
        self.wait_timer = 0

    def check_attack(self):
        """Проверка возможности атаки"""
        if not self.player or not self.can_attack or self.is_attacking or self.has_attacked:
            return

        dx = self.player.center_x - self.center_x
        dy = self.player.center_y - self.center_y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance <= self.settings.min_attack_distance:
            self.start_attack()

    def update_group_behavior(self):
        """Обновление группового поведения"""
        if not self.group:
            return

        # Если мы лидер, обновляем информацию о группе
        if self.is_group_leader:
            self.update_group_center_and_direction()

        # Проверяем расстояние до лидера группы
        if not self.is_group_leader and self.group_leader:
            dx = self.group_leader.center_x - self.center_x
            dy = self.group_leader.center_y - self.center_y
            distance = math.sqrt(dx ** 2 + dy ** 2)

            if distance > self.settings.max_group_distance:
                self.return_to_group()

    def update_group_center_and_direction(self):
        """Обновление центра и направления группы"""
        if len(self.group) <= 1:
            return

        center_x_sum = 0
        center_y_sum = 0
        direction_x_sum = 0
        direction_y_sum = 0
        speed_sum = 0
        active_mice = 0

        for mouse in self.group:
            if mouse.state == MouseState.DEAD:
                continue

            center_x_sum += mouse.center_x
            center_y_sum += mouse.center_y

            speed = math.sqrt(mouse.change_x ** 2 + mouse.change_y ** 2)
            if speed > 0.1:
                direction_x_sum += mouse.change_x / speed
                direction_y_sum += mouse.change_y / speed
                speed_sum += speed

            active_mice += 1

        if active_mice > 0:
            # Центр группы
            group_center_x = center_x_sum / active_mice
            group_center_y = center_y_sum / active_mice

            # Направление группы
            group_speed = math.sqrt(direction_x_sum ** 2 + direction_y_sum ** 2)
            if group_speed > 0:
                group_direction = (direction_x_sum / group_speed, direction_y_sum / group_speed)
            else:
                group_direction = (0, 0)

    def return_to_group(self):
        """Возврат к группе"""
        if not self.group_leader:
            return

        target_x, target_y = self.get_formation_position()

        if target_x and target_y:
            dx = target_x - self.center_x
            dy = target_y - self.center_y
            distance = math.sqrt(dx ** 2 + dy ** 2)

            if distance > 0:
                self.desired_direction = (dx / distance, dy / distance)

    def get_formation_position(self):
        """Получение позиции в формации"""
        if not self.group_leader:
            return None, None

        leader_x = self.group_leader.center_x
        leader_y = self.group_leader.center_y

        # Базовое положение за лидером
        base_x = leader_x + self.formation_offset[0]
        base_y = leader_y + self.formation_offset[1]

        # Если лидер движется, добавляем смещение по направлению движения
        if self.group_leader.change_x != 0 or self.group_leader.change_y != 0:
            speed = math.sqrt(self.group_leader.change_x ** 2 + self.group_leader.change_y ** 2)
            if speed > 0:
                direction_x = self.group_leader.change_x / speed
                direction_y = self.group_leader.change_y / speed

                # Поворачиваем offset в направлении движения лидера
                angle = math.atan2(direction_y, direction_x)
                rotated_offset_x = (self.formation_offset[0] * math.cos(angle) -
                                    self.formation_offset[1] * math.sin(angle))
                rotated_offset_y = (self.formation_offset[0] * math.sin(angle) +
                                    self.formation_offset[1] * math.cos(angle))

                base_x = leader_x + rotated_offset_x
                base_y = leader_y + rotated_offset_y

        return base_x, base_y

    def take_damage(self, damage):
        """Получение урона"""
        self.health -= damage

        if self.health <= 0:
            self.die()
        else:
            # При получении урона начинаем преследовать
            if self.state in [MouseState.PATROLLING, MouseState.RETREATING]:
                self.start_chasing()

    def die(self):
        """Смерть мыши"""
        self.state = MouseState.DEAD
        self.change_x = 0
        self.change_y = 0

        # Удаляем из группы
        for mouse in self.group:
            if mouse != self:
                mouse.group.remove(self)

        # Если умер лидер, выбираем нового
        if self.is_group_leader and len(self.group) > 1:
            for mouse in self.group:
                if mouse != self and mouse.state != MouseState.DEAD:
                    mouse.is_group_leader = True
                    mouse.group_leader = mouse
                    break

        # Удаляем из общего списка
        if self in EnemyMouse.all_mice:
            EnemyMouse.all_mice.remove(self)

    def find_or_create_group(self):
        """Поиск или создание группы"""
        nearby_mice = self.find_nearby_mice()

        if len(nearby_mice) >= self.settings.min_group_size - 1:
            self.create_group(nearby_mice)
        else:
            self.join_nearby_group()

    def find_nearby_mice(self):
        """Поиск ближайших мышей"""
        nearby_mice = []

        for mouse in EnemyMouse.all_mice:
            if mouse == self or mouse.state == MouseState.DEAD or mouse.group:
                continue

            dx = mouse.center_x - self.center_x
            dy = mouse.center_y - self.center_y
            distance = math.sqrt(dx ** 2 + dy ** 2)

            if distance <= self.settings.group_formation_radius:
                nearby_mice.append(mouse)

        return nearby_mice

    def create_group(self, mice):
        """Создание новой группы"""
        self.group.clear()
        self.group.append(self)
        self.is_group_leader = True
        self.group_leader = self

        # Добавляем ближайших мышей
        group_size = min(len(mice) + 1, self.settings.max_group_size)
        for i in range(group_size - 1):
            if i < len(mice):
                self.group.append(mice[i])
                mice[i].join_group(self)

    def join_group(self, leader):
        """Вступление в существующую группу"""
        if self.group or self.group_leader:
            return

        self.group_leader = leader
        self.is_group_leader = False

        if self not in leader.group:
            leader.group.append(self)

        self.group = leader.group
        self.group_formation_index = len(self.group) - 1

    def join_nearby_group(self):
        """Вступление в ближайшую группу"""
        for mouse in EnemyMouse.all_mice:
            if (mouse != self and mouse.is_group_leader and
                    len(mouse.group) < self.settings.max_group_size):

                dx = mouse.center_x - self.center_x
                dy = mouse.center_y - self.center_y
                distance = math.sqrt(dx ** 2 + dy ** 2)

                if distance <= self.settings.group_formation_radius * 2:
                    self.join_group(mouse)
                    return


class GameView(arcade.View):
    """Класс игровой сцены"""

    def __init__(self, difficulty, location):
        super().__init__()
        self.difficulty = difficulty
        self.location = location
        self.location_settings = LocationSettings(location)
        self.game_state = GameState.PLAYING

        # Спрайты
        self.player = None
        self.player_list = None
        self.enemy_list = None
        self.mouse_list = None
        self.wall_list = None
        self.ground_list = None

        # Управление
        self.left_pressed = False
        self.right_pressed = False
        self.up_pressed = False
        self.down_pressed = False

        # Управление мышью
        self.mouse_left_pressed = False
        self.mouse_x = 0
        self.mouse_y = 0

        # Время и спавн
        self.spawn_timer = 0
        self.mouse_spawn_timer = 0
        self.game_time = 0

        # Настройки спавна в зависимости от локации
        self.enemy_spawn_interval = 2.0 / self.location_settings.spawn_rate_multiplier
        self.mouse_spawn_interval = 3.0 / self.location_settings.spawn_rate_multiplier
        self.max_enemies = int(20 * self.location_settings.enemy_count_multiplier)
        self.max_mice = int(10 * self.location_settings.enemy_count_multiplier)

        # Камеры
        self.camera = None  # Камера для игрового мира
        self.gui_camera = None  # Камера для интерфейса (не двигается)

        # Патрульные точки для мышей
        self.mouse_patrol_points = []

        # Тексты для HUD
        self.hud_texts = []

        # Инициализация
        self.setup()

    def setup(self):
        """Настройка игры"""
        print(f"Запуск игры: сложность={self.difficulty.value}, локация={self.location.value}")
        print(f"Настройки локации: {self.location_settings.description}")

        # Создание спрайт-листов
        self.player = Player(self.difficulty, self.location)
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)

        self.enemy_list = arcade.SpriteList()
        self.mouse_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList()
        self.ground_list = arcade.SpriteList()

        # Создание фона (земли) в зависимости от локации
        self.create_ground()

        # Создание стен в зависимости от локации
        self.create_walls()

        # Инициализация камер
        self.camera = arcade.Camera2D()
        self.gui_camera = arcade.Camera2D()

        # Создание патрульных точек для мышей
        self.create_mouse_patrol_points()

        # Создание текстов для HUD
        self.create_hud_texts()

        # Начальные враги
        initial_enemies = min(5, int(5 * self.location_settings.enemy_count_multiplier))
        for _ in range(initial_enemies):
            self.spawn_enemy()

        # Начальные мыши
        initial_mice = min(3, int(3 * self.location_settings.enemy_count_multiplier))
        for _ in range(initial_mice):
            self.spawn_mouse()

        print(f"Игра инициализирована. Макс врагов: {self.max_enemies}, макс мышей: {self.max_mice}")

    def create_ground(self):
        """Создание фона (земли) в зависимости от локации"""
        # Создаем текстуру для земли
        try:
            ground_texture = arcade.load_texture(self.location_settings.ground_texture)
            # Создаем несколько тайлов для покрытия всей карты
            tile_size = 128
            for x in range(0, SCREEN_WIDTH * 2, tile_size):
                for y in range(0, SCREEN_HEIGHT * 2, tile_size):
                    ground = arcade.Sprite(
                        texture=ground_texture,
                        scale=1.0,
                        center_x=x,
                        center_y=y
                    )
                    self.ground_list.append(ground)
        except:
            # Если текстура не загрузилась, создаем простой цветной фон
            pass

    def create_walls(self):
        """Создание стен в зависимости от локации"""
        # Количество стен зависит от локации
        if self.location == Location.FOREST:
            wall_count = 8  # Много укрытий в лесу
        elif self.location == Location.CITY:
            wall_count = 5  # Среднее количество в городе
        elif self.location == Location.GRAVEYARD:
            wall_count = 6  # Надгробия в качестве укрытий
        elif self.location == Location.LABORATORY:
            wall_count = 10  # Много оборудования в лаборатории
        else:
            wall_count = 5

        for i in range(wall_count):
            wall = arcade.SpriteSolidColor(
                50, 50,
                self.location_settings.wall_color
            )
            wall.center_x = random.randint(100, SCREEN_WIDTH * 2 - 100)
            wall.center_y = random.randint(100, SCREEN_HEIGHT * 2 - 100)
            self.wall_list.append(wall)

    def create_mouse_patrol_points(self):
        """Создание точек патрулирования для мышей"""
        # Точки патрулирования в зависимости от локации
        if self.location == Location.FOREST:
            self.mouse_patrol_points = [
                (300, 300),
                (900, 300),
                (900, 700),
                (300, 700),
            ]
        elif self.location == Location.CITY:
            self.mouse_patrol_points = [
                (200, 200),
                (1000, 200),
                (1000, 600),
                (200, 600),
            ]
        elif self.location == Location.GRAVEYARD:
            self.mouse_patrol_points = [
                (400, 400),
                (800, 400),
                (800, 800),
                (400, 800),
            ]
        elif self.location == Location.LABORATORY:
            self.mouse_patrol_points = [
                (150, 150),
                (1050, 150),
                (1050, 650),
                (150, 650),
            ]

    def create_hud_texts(self):
        """Создание текстов для HUD"""
        self.hud_texts = [
            # Здоровье
            arcade.Text(
                f"HP: {int(self.player.health)}/{int(self.player.max_health)}",
                20,
                SCREEN_HEIGHT - 45,
                arcade.color.WHITE,
                14
            ),
            # Счет
            arcade.Text(
                f"Убито: {self.player.score}",
                20,
                SCREEN_HEIGHT - 70,
                arcade.color.WHITE,
                14
            ),
            # Локация
            arcade.Text(
                f"Локация: {self.location.value.upper()}",
                SCREEN_WIDTH - 200,
                SCREEN_HEIGHT - 30,
                self.get_location_color(),
                14
            ),
            # Сложность
            arcade.Text(
                f"Сложность: {self.difficulty.value.upper()}",
                SCREEN_WIDTH - 200,
                SCREEN_HEIGHT - 60,
                self.get_difficulty_color(),
                14
            ),
            # Время
            arcade.Text(
                f"Время: {int(self.game_time)}с",
                SCREEN_WIDTH - 200,
                SCREEN_HEIGHT - 90,
                arcade.color.WHITE,
                14
            ),
            # Враги
            arcade.Text(
                f"Врагов: {len(self.enemy_list)}/{self.max_enemies}",
                SCREEN_WIDTH - 200,
                SCREEN_HEIGHT - 120,
                arcade.color.WHITE,
                14
            ),
            # Мыши
            arcade.Text(
                f"Мышей: {len(self.mouse_list)}/{self.max_mice}",
                SCREEN_WIDTH - 200,
                SCREEN_HEIGHT - 150,
                arcade.color.WHITE,
                14
            ),
            # Подсказка
            arcade.Text(
                "ЛКМ - стрельба | ESC - меню",
                SCREEN_WIDTH // 2 - 150,
                30,
                arcade.color.WHITE,
                14,
                anchor_x="center"
            )
        ]

    def update_hud_texts(self):
        """Обновление текстов HUD"""
        self.hud_texts[0].text = f"HP: {int(self.player.health)}/{int(self.player.max_health)}"
        self.hud_texts[1].text = f"Убито: {self.player.score}"
        self.hud_texts[2].text = f"Локация: {self.location.value.upper()}"
        self.hud_texts[2].color = self.get_location_color()
        self.hud_texts[3].text = f"Сложность: {self.difficulty.value.upper()}"
        self.hud_texts[3].color = self.get_difficulty_color()
        self.hud_texts[4].text = f"Время: {int(self.game_time)}с"
        self.hud_texts[5].text = f"Врагов: {len(self.enemy_list)}/{self.max_enemies}"
        self.hud_texts[6].text = f"Мышей: {len(self.mouse_list)}/{self.max_mice}"

    def on_draw(self):
        """Отрисовка игры"""
        self.clear()

        # Устанавливаем цвет фона в зависимости от локации
        arcade.set_background_color(self.location_settings.background_color)

        # Активируем игровую камеру для отрисовки мира
        self.camera.use()

        # Отрисовка фона (земли)
        self.ground_list.draw()

        # Отрисовка спрайтов (игровой мир)
        self.wall_list.draw()
        self.player_list.draw()
        self.enemy_list.draw()
        self.mouse_list.draw()
        self.player.bullet_list.draw()

        # Активируем GUI камеру для отрисовки интерфейса
        self.gui_camera.use()

        # Обновляем тексты HUD
        self.update_hud_texts()

        # Отрисовка HUD (интерфейса) - фиксированные координаты
        self.draw_hud()

        # Отрисовка текстов HUD
        for text in self.hud_texts:
            text.draw()

        # Если игра окончена
        if self.game_state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.game_state == GameState.VICTORY:
            self.draw_victory()

    def draw_hud(self):
        """Отрисовка интерфейса - фиксированные координаты экрана"""
        # Панель здоровья
        health_width = 200
        health_height = 20
        health_x = 20
        health_y = SCREEN_HEIGHT - 30

        # Фон здоровья
        arcade.draw_lbwh_rectangle_filled(
            health_x,
            health_y - health_height // 2,
            health_width,
            health_height,
            arcade.color.DARK_RED
        )

        # Текущее здоровье
        health_percent = self.player.health / self.player.max_health
        current_width = health_width * health_percent
        health_color = arcade.color.GREEN
        if health_percent < 0.3:
            health_color = arcade.color.RED
        elif health_percent < 0.6:
            health_color = arcade.color.YELLOW

        arcade.draw_lbwh_rectangle_filled(
            health_x,
            health_y - health_height // 2,
            current_width,
            health_height,
            health_color
        )

        # Контур здоровья
        arcade.draw_lbwh_rectangle_outline(
            health_x,
            health_y - health_height // 2,
            health_width,
            health_height,
            arcade.color.WHITE,
            2
        )

    def get_difficulty_color(self):
        """Получение цвета для сложности"""
        if self.difficulty == Difficulty.EASY:
            return arcade.color.GREEN
        elif self.difficulty == Difficulty.NORMAL:
            return arcade.color.YELLOW
        elif self.difficulty == Difficulty.HARD:
            return arcade.color.RED
        return arcade.color.WHITE

    def get_location_color(self):
        """Получение цвета для локации"""
        if self.location == Location.FOREST:
            return arcade.color.GREEN
        elif self.location == Location.CITY:
            return arcade.color.GRAY
        elif self.location == Location.GRAVEYARD:
            return arcade.color.PURPLE
        elif self.location == Location.LABORATORY:
            return arcade.color.BLUE
        return arcade.color.WHITE

    def draw_game_over(self):
        """Отрисовка экрана поражения"""
        # Используем GUI камеру для экрана поражения
        self.gui_camera.use()

        arcade.draw_lbwh_rectangle_filled(
            SCREEN_WIDTH // 2 - 250,
            SCREEN_HEIGHT // 2 - 150,
            500, 300,
            arcade.color.BLACK
        )

        game_over_text = arcade.Text(
            "ВЫ ПРОИГРАЛИ",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 50,
            arcade.color.RED,
            36,
            anchor_x="center"
        )
        game_over_text.draw()

        score_text = arcade.Text(
            f"Счет: {self.player.score}",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2,
            arcade.color.WHITE,
            24,
            anchor_x="center"
        )
        score_text.draw()

        location_text = arcade.Text(
            f"Локация: {self.location.value.upper()}",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 30,
            self.get_location_color(),
            20,
            anchor_x="center"
        )
        location_text.draw()

        menu_text = arcade.Text(
            "Нажмите ESC для выхода в меню",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 100,
            arcade.color.WHITE,
            18,
            anchor_x="center"
        )
        menu_text.draw()

    def draw_victory(self):
        """Отрисовка экрана победы"""
        # Используем GUI камеру для экрана победы
        self.gui_camera.use()

        arcade.draw_lbwh_rectangle_filled(
            SCREEN_WIDTH // 2 - 250,
            SCREEN_HEIGHT // 2 - 150,
            500, 300,
            arcade.color.DARK_BLUE
        )

        victory_text = arcade.Text(
            "ПОБЕДА!",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 50,
            arcade.color.GOLD,
            36,
            anchor_x="center"
        )
        victory_text.draw()

        score_text = arcade.Text(
            f"Счет: {self.player.score}",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2,
            arcade.color.WHITE,
            24,
            anchor_x="center"
        )
        score_text.draw()

        location_text = arcade.Text(
            f"Локация: {self.location.value.upper()}",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 30,
            self.get_location_color(),
            20,
            anchor_x="center"
        )
        location_text.draw()

        menu_text = arcade.Text(
            "Нажмите ESC для выхода в меню",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 100,
            arcade.color.WHITE,
            18,
            anchor_x="center"
        )
        menu_text.draw()

    def spawn_enemy(self):
        """Создание нового врага"""
        if len(self.enemy_list) < self.max_enemies:
            enemy = Enemy(self.player, self.difficulty, self.location)
            self.enemy_list.append(enemy)

    def spawn_mouse(self):
        """Создание новой мыши"""
        if len(self.mouse_list) < self.max_mice:
            mouse = EnemyMouse(self.player, self.difficulty, self.location)

            # Устанавливаем случайную начальную позицию
            side = random.randint(0, 3)
            if side == 0:  # Сверху
                mouse.center_x = random.randint(100, SCREEN_WIDTH * 2 - 100)
                mouse.center_y = SCREEN_HEIGHT * 2 + 50
            elif side == 1:  # Справа
                mouse.center_x = SCREEN_WIDTH * 2 + 50
                mouse.center_y = random.randint(100, SCREEN_HEIGHT * 2 - 100)
            elif side == 2:  # Снизу
                mouse.center_x = random.randint(100, SCREEN_WIDTH * 2 - 100)
                mouse.center_y = -50
            else:  # Слева
                mouse.center_x = -50
                mouse.center_y = random.randint(100, SCREEN_HEIGHT * 2 - 100)

            # Устанавливаем точки патрулирования
            mouse.patrol_points = self.mouse_patrol_points.copy()
            mouse.current_patrol_index = random.randint(0, len(self.mouse_patrol_points) - 1)

            # Ищем или создаем группу
            mouse.find_or_create_group()

            self.mouse_list.append(mouse)

    def on_update(self, delta_time):
        """Обновление игровой логики - вызывается автоматически Arcade"""
        if self.game_state != GameState.PLAYING:
            return

        # Обновление времени
        self.game_time += delta_time
        self.spawn_timer += delta_time
        self.mouse_spawn_timer += delta_time

        # Спавн врагов
        if self.spawn_timer > self.enemy_spawn_interval:
            self.spawn_enemy()
            self.spawn_timer = 0

        # Спавн мышей
        if self.mouse_spawn_timer > self.mouse_spawn_interval:
            self.spawn_mouse()
            self.mouse_spawn_timer = 0

        # Движение игрока
        self.player.change_x = 0
        self.player.change_y = 0

        # Получаем векторы движения
        move_x = 0
        move_y = 0

        if self.up_pressed:
            move_y = 1
        if self.down_pressed:
            move_y = -1
        if self.left_pressed:
            move_x = -1
        if self.right_pressed:
            move_x = 1

        # Нормализация диагонального движения (как в Unity)
        if move_x != 0 and move_y != 0:
            # Диагональное движение: нормализуем вектор
            length = math.sqrt(move_x ** 2 + move_y ** 2)
            move_x /= length
            move_y /= length

        # Устанавливаем скорость с учетом диагональной нормализации
        self.player.change_x = move_x * self.player.speed
        self.player.change_y = move_y * self.player.speed

        # Автоматическая стрельба при зажатой левой кнопке мыши
        if self.mouse_left_pressed:
            # Преобразуем экранные координаты мыши в мировые
            world_x = self.mouse_x + self.camera.position[0] - SCREEN_WIDTH / 2
            world_y = self.mouse_y + self.camera.position[1] - SCREEN_HEIGHT / 2
            self.player.shoot(world_x, world_y)

        # Обновляем все спрайты, передавая delta_time
        self.player_list.update(delta_time)
        self.enemy_list.update(delta_time)
        self.mouse_list.update(delta_time)
        self.player.bullet_list.update(delta_time)

        # Проверка столкновений пуль с врагами
        for bullet in self.player.bullet_list:
            hit_list = arcade.check_for_collision_with_list(bullet, self.enemy_list)
            for enemy in hit_list:
                enemy.health -= bullet.damage
                bullet.remove_from_sprite_lists()
                if enemy.health <= 0:
                    enemy.remove_from_sprite_lists()
                    self.player.score += 1

        # Проверка столкновений пуль с мышами
        for bullet in self.player.bullet_list:
            hit_list = arcade.check_for_collision_with_list(bullet, self.mouse_list)
            for mouse in hit_list:
                mouse.take_damage(bullet.damage)
                bullet.remove_from_sprite_lists()
                if mouse.health <= 0:
                    mouse.remove_from_sprite_lists()
                    self.player.score += 2  # Мыши дают больше очков

        # Проверка столкновений мышей с игроком
        for mouse in self.mouse_list:
            if arcade.check_for_collision(mouse, self.player):
                # Если мышь атакует
                if mouse.state == MouseState.ATTACKING and not mouse.has_attacked:
                    self.player.health -= mouse.damage
                    mouse.has_attacked = True

        # Условия окончания игры
        if self.player.health <= 0:
            self.game_state = GameState.GAME_OVER
        elif self.player.score >= 100:  # Увеличиваем счет для победы
            self.game_state = GameState.VICTORY

        # Камера следит за игроком
        # Вычисляем позицию камеры так, чтобы игрок был в центре
        target_x = self.player.center_x
        target_y = self.player.center_y

        # Устанавливаем позицию камеры
        self.camera.position = (target_x, target_y)

    def on_key_press(self, key, modifiers):
        """Обработка нажатия клавиш"""
        # Используем коды клавиш вместо символов
        if key == arcade.key.W or key == arcade.key.UP:
            self.up_pressed = True
        elif key == arcade.key.S or key == arcade.key.DOWN:
            self.down_pressed = True
        elif key == arcade.key.A or key == arcade.key.LEFT:
            self.left_pressed = True
        elif key == arcade.key.D or key == arcade.key.RIGHT:
            self.right_pressed = True
        elif key == arcade.key.ESCAPE:
            menu_view = MainMenuView()
            self.window.show_view(menu_view)

    def on_key_release(self, key, modifiers):
        """Обработка отпускания клавиш"""
        if key == arcade.key.W or key == arcade.key.UP:
            self.up_pressed = False
        elif key == arcade.key.S or key == arcade.key.DOWN:
            self.down_pressed = False
        elif key == arcade.key.A or key == arcade.key.LEFT:
            self.left_pressed = False
        elif key == arcade.key.D or key == arcade.key.RIGHT:
            self.right_pressed = False

    def on_mouse_press(self, x, y, button, modifiers):
        """Обработка нажатия мыши"""
        if self.game_state != GameState.PLAYING:
            return

        if button == arcade.MOUSE_BUTTON_LEFT:
            self.mouse_left_pressed = True
            self.mouse_x = x
            self.mouse_y = y

            # Стреляем сразу при нажатии (первый выстрел)
            world_x = x + self.camera.position[0] - SCREEN_WIDTH / 2
            world_y = y + self.camera.position[1] - SCREEN_HEIGHT / 2
            self.player.shoot(world_x, world_y)

    def on_mouse_release(self, x, y, button, modifiers):
        """Обработка отпускания мыши"""
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.mouse_left_pressed = False

    def on_mouse_motion(self, x, y, dx, dy):
        """Обработка движения мыши"""
        self.mouse_x = x
        self.mouse_y = y


def main():
    """Основная функция"""
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    menu_view = MainMenuView()
    window.show_view(menu_view)
    arcade.run()


if __name__ == "__main__":
    main()