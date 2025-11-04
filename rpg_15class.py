import abc
import random
import colorama
from colorama import Fore, Back, Style

colorama.init(autoreset=True)


def roll_dice(min_val=1, max_val=20):
    """Кидок кубика D20 (за замовчуванням)"""
    roll = random.randint(min_val, max_val)
    print(f"🎲 Кубик показує: {Style.BRIGHT}{Fore.YELLOW}{roll}{Style.RESET_ALL}")
    return roll


class BaseEntity(abc.ABC):
    def __init__(self, name, level, max_hp, max_mp, strength, dexterity, intelligence, defense, agility, luck):
        self.name = name
        self.level = level
        self._max_hp = max_hp
        self._current_hp = max_hp
        self._max_mp = max_mp
        self._current_mp = max_mp
        self.strength = strength
        self.dexterity = dexterity
        self.intelligence = intelligence
        self.defense = defense
        self.agility = agility
        self.luck = luck
        self.status_effects = []
        self.is_alive = True

    @property
    def current_hp(self):
        return self._current_hp

    @current_hp.setter
    def current_hp(self, value):
        if value < 0:
            self._current_hp = 0
            self.is_alive = False
        elif value > self._max_hp:
            self._current_hp = self._max_hp
        else:
            self._current_hp = value

    def take_damage(self, amount):
        actual_damage = max(0, int(amount) - int(self.defense))
        self.current_hp -= actual_damage
        print(f"{self.name} отримує {Style.BRIGHT}{Fore.RED}{actual_damage} шкоди{Style.RESET_ALL}. "
              f"Залишилось {Fore.GREEN}{self.current_hp} HP{Style.RESET_ALL}.")

        if self.current_hp == 0 and self.is_alive:
            self.die()
        return actual_damage

    def heal(self, amount):
        self.current_hp += amount
        print(f"{self.name} {Fore.GREEN}відновлює {amount} HP{Style.RESET_ALL}. "
              f"Поточне здоров'я: {Fore.GREEN}{self.current_hp} HP{Style.RESET_ALL}.")

    def use_mp(self, cost):
        if self._current_mp >= cost:
            self._current_mp -= cost
            return True
        print(f"{Fore.MAGENTA}Недостатньо мани! Потрібно {cost}, є {self._current_mp}{Style.RESET_ALL}")
        return False

    def die(self):
        print(f"{Style.BRIGHT}{Fore.RED}{self.name} було переможено!{Style.RESET_ALL}")
        self.is_alive = False

    def apply_status_effect(self, effect_name, duration):
        print(f"{self.name} тепер під ефектом '{effect_name}' на {duration} ходів.")
        self.status_effects.append({"name": effect_name, "duration": duration})

    @abc.abstractmethod
    def attack(self, target):
        pass

    @abc.abstractmethod
    def display_status(self):
        pass


class BaseItem(abc.ABC):
    def __init__(self, name, description, value, rarity, weight, item_id, stackable, max_stack):
        self.name = name
        self.description = description
        self.value = value
        self.rarity = rarity
        self.weight = weight
        self.item_id = item_id
        self.stackable = stackable
        self.max_stack = max_stack
        self.owner = None
        self.is_quest_item = False

    @abc.abstractmethod
    def use(self, target):
        pass

    def get_tooltip(self):
        return f"[{self.name}] ({self.rarity})\n" \
               f"Ціна: {self.value} золота, Вага: {self.weight}\n" \
               f"{self.description}"

    def set_owner(self, entity):
        self.owner = entity
        if entity:
            # не дуже спамимо якщо owner це None під час ініціалізації
            print(f"{self.name} тепер належить {entity.name}.")
        else:
            print(f"{self.name} більше не в інвентарі (екіпіровано або викинуто).")

    def drop(self):
        if self.owner:
            print(f"{self.owner.name} викидає {self.name}.")
            self.owner = None
        else:
            print(f"{self.name} вже на землі.")

    def compare(self, other_item):
        if self.value > other_item.value:
            print(f"{self.name} дорожчий за {other_item.name}.")
        elif self.value < other_item.value:
            print(f"{self.name} дешевший за {other_item.name}.")
        else:
            print(f"{self.name} коштує стільки ж, скільки {other_item.name}.")


class Inventory:
    def __init__(self, owner, max_slots):
        self._items = {}
        self._max_slots = max_slots
        self._current_slots = 0
        self.owner = owner
        self.current_weight = 0
        self.max_weight = max(1, owner.strength * 10)
        self.sort_preference = "name"
        self.last_item_added = None
        self.last_item_removed = None
        self.is_locked = False

    def add_item(self, item):
        if self.is_locked:
            print("Інвентар замкнено.")
            return False

        if (self.current_weight + item.weight) > self.max_weight:
            print(f"Недостатньо місця! Перевищено ліміт ваги.")
            return False

        item.set_owner(self.owner)

        if item.stackable and item.name in self._items:
            if self._items[item.name][1] < item.max_stack:
                self._items[item.name][1] += 1
                self.current_weight += item.weight
                self.last_item_added = item
                print(f"Додано 1 {item.name}. Всього: {self._items[item.name][1]}")
                return True
            else:
                print(f"Стек {item.name} повний.")
                item.set_owner(None)
                return False

        if self._current_slots >= self._max_slots:
            print("Інвентар повний! Немає вільних слотів.")
            item.set_owner(None)
            return False

        self._items[item.name] = [item, 1]
        self._current_slots += 1
        self.current_weight += item.weight
        self.last_item_added = item
        print(f"Предмет {item.name} додано до інвентаря.")
        return True

    def remove_item(self, item_name, quantity=1):
        if item_name not in self._items:
            print(f"Предмет '{item_name}' не знайдено.")
            return None

        item_obj, current_quantity = self._items[item_name]

        if current_quantity > quantity:
            self._items[item_name][1] -= quantity
            self.current_weight -= item_obj.weight * quantity
            print(f"Видалено {quantity} {item_name}.")
            return item_obj
        del self._items[item_name]
        self._current_slots -= 1
        self.current_weight -= item_obj.weight * current_quantity
        item_obj.set_owner(None)
        print(f"Видалено останній {item_name} з інвентаря.")
        return item_obj

    def find_item(self, item_name):
        if item_name in self._items:
            return self._items[item_name][0]
        return None

    def list_items(self):
        if self.is_empty():
            print(f"Інвентар {self.owner.name} порожній.")
            return

        print(f"--- Інвентар {self.owner.name} ---")
        print(f"(Слоти: {self._current_slots}/{self._max_slots} | Вага: {self.current_weight}/{self.max_weight})")
        for name, data in self._items.items():
            item_obj, quantity = data
            print(f"* {name} (x{quantity}) - {item_obj.description}")
        print("---------------------------------")

    def is_empty(self):
        return self._current_slots == 0

    def get_random_item(self):
        if not self.is_empty():
            random_name = random.choice(list(self._items.keys()))
            return self._items[random_name][0]
        return None


class Player(BaseEntity):
    def __init__(self, name, level, max_hp, max_mp, strength, dexterity, intelligence, defense, agility, luck,
                 player_class):
        super().__init__(name, level, max_hp, max_mp, strength, dexterity, intelligence, defense, agility, luck)
        self.experience = 0
        self.exp_to_next_level = 100
        self.gold = 50
        self.inventory = Inventory(owner=self, max_slots=20)
        self.equipment = {
            "weapon": None,
            "armor": None,
            "shield": None
        }
        self.quest_log = []
        self.player_class = player_class
        self.skill_points = 0
        self.base_strength = strength
        self.base_defense = defense

    def gain_experience(self, amount):
        self.experience += amount
        print(f"{self.name} отримує {amount} досвіду.")
        while self.experience >= self.exp_to_next_level:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.experience -= self.exp_to_next_level
        self.exp_to_next_level = int(self.exp_to_next_level * 1.5)

        self._max_hp += 10
        self.strength += 2
        self.defense += 1
        self.skill_points += 1

        self.current_hp = self._max_hp
        print(f"{Style.BRIGHT}{Fore.YELLOW}ДІНЬ! {self.name} досяг {self.level} рівня! Стати покращено.{Style.RESET_ALL}")

    def equip_item(self, item_name):
        item = self.inventory.find_item(item_name)
        if item:
            if isinstance(item, Weapon):
                if self.equipment["weapon"]:
                    self.inventory.add_item(self.equipment["weapon"])
                self.equipment["weapon"] = self.inventory.remove_item(item_name)
                print(f"{self.name} екіпірував {item.name}.")
            elif isinstance(item, Armor):
                if self.equipment["armor"]:
                    # зняти попередню броню і повернути в інвентар
                    self.inventory.add_item(self.equipment["armor"])
                    self.equipment["armor"] = None
                armor_obj = self.inventory.remove_item(item_name)
                self.equipment["armor"] = armor_obj
                self.defense += armor_obj.defense_bonus
                print(f"{self.name} екіпірував {item.name}, захист +{armor_obj.defense_bonus}.")
            else:
                print(f"{item.name} не можна екіпірувати.")
        else:
            print(f"Предмет '{item_name}' не знайдено в інвентарі.")

    def attack(self, target):
        if not target.is_alive:
            print(f"{target.name} вже переможений.")
            return

        print(f"{self.name} атакує {target.name}!")
        roll = roll_dice()
        hit_threshold = 6  # базовий поріг попадання
        hit_success = roll + int(self.dexterity / 2) >= hit_threshold

        if not hit_success:
            print(f"{self.name} промахнувся!")
            return

        base_damage = self.strength
        if self.equipment["weapon"]:
            weapon_damage = self.equipment["weapon"].calculate_damage(self)
            base_damage += weapon_damage
            print(f"З {Fore.MAGENTA}{self.equipment['weapon'].name}{Style.RESET_ALL} (додатково {weapon_damage} шкоди)")
            self.equipment["weapon"].on_hit_effect(target)

        # критичний удар по роллу D20 або по вдачі
        if roll == 20 or random.randint(1, 100) <= self.luck:
            base_damage *= 2
            print(f"{Style.BRIGHT}{Fore.YELLOW}Критичний удар!{Style.RESET_ALL}")

        target.take_damage(base_damage)

    def display_status(self):
        print(Style.BRIGHT + "=" * 30)
        print(f"ІМ'Я: {Fore.CYAN}{self.name}{Style.RESET_ALL} ({self.player_class}) | РІВЕНЬ: {self.level}")
        print(f"HP: {Fore.GREEN}{self.current_hp} / {self._max_hp}{Style.RESET_ALL} | MP: {Fore.BLUE}{self._current_mp} / {self._max_mp}{Style.RESET_ALL}")
        print(f"ДОСВІД: {Fore.YELLOW}{self.experience} / {self.exp_to_next_level}{Style.RESET_ALL}")
        print(f"ЗОЛОТО: {Fore.YELLOW}{self.gold} G{Style.RESET_ALL}")
        print(f"СТАТИ: [СИЛ: {self.strength}, ЗАХ: {self.defense}, ІНТ: {self.intelligence}]")
        print(f"ЗБРОЯ: {Fore.MAGENTA}{self.equipment['weapon'].name if self.equipment['weapon'] else 'Немає'}{Style.RESET_ALL}")
        print(Style.BRIGHT + "=" * 30)


class Warrior(Player):
    def __init__(self, name):
        super().__init__(name, 1, 150, 20, 15, 8, 5, 12, 7, 5, "Воїн")
        self.rage = 0
        self.max_rage = 100
        self.block_chance = 15
        self.parry_chance = 10
        self.heavy_armor_proficiency = True
        self.dual_wield = False
        self.berserk_mode = False
        self.last_spell_used = "None"
        self.taunt_target = None
        self.preferred_weapon_type = "Меч"

    def gain_rage(self, amount):
        self.rage = min(self.max_rage, self.rage + amount)
        print(f"{self.name} отримує {amount} люті. Поточна лють: {self.rage}")

    def take_damage(self, amount):
        actual_damage = super().take_damage(amount)
        if self.is_alive:
            self.gain_rage(int(actual_damage / 2))

    def attack(self, target):
        # використовує базову логіку з додаванням шансів блокувати/парирувати
        roll = roll_dice()
        if roll + int(self.agility / 2) < 5:
            print(f"{self.name} скутий та промахується!")
            return
        super().attack(target)
        if self.is_alive and target.is_alive:
            self.gain_rage(10)

    def shield_bash(self, target):
        if self.rage >= 30:
            self.rage -= 30
            print(f"{self.name} використовує 'Удар Щитом' по {target.name}!")
            damage = self.defense + int(self.strength / 2)
            target.take_damage(damage)
            if random.randint(1, 100) < 50:
                target.apply_status_effect("stunned", 1)
        else:
            print("Недостатньо люті для 'Удару Щитом'!")

    def go_berserk(self):
        if self.rage >= 80:
            self.rage = 0
            self.berserk_mode = True
            self.strength = int(self.strength * 1.5)
            self.defense = int(self.defense / 2)
            print(f"{self.name} впадає в лють! Сила збільшена, захист зменшений!")
        else:
            print("Недостатньо люті для Берсерка!")


class Goblin(BaseEntity):
    def __init__(self, name="Гоблін-розбійник"):
        super().__init__(name, 1, 50, 0, 8, 12, 3, 5, 10, 5)
        self.loot_table = ["Мале Зілля Здоров'я", "Іржавий Кинджал", "Золота Монета"]
        self.experience_reward = 25
        self.aggro_radius = 10
        self.spawn_point = (0, 0)
        self.patrol_path = []
        self.is_quest_mob = False
        self.faction = "Monsters"
        self.flee_threshold = 0.2
        self.call_for_help_radius = 5
        self.stolen_item = None

    def attack(self, target):
        if not target.is_alive:
            return

        print(f"{self.name} дико верещить і б'є {target.name}!")
        roll = roll_dice()
        damage = self.strength
        if roll >= 19:
            print(f"{self.name} кидає пісок в очі!")
            damage += 5
            target.apply_status_effect("blinded", 1)
        elif roll <= 3:
            print(f"{self.name} промахнувся!")
            return

        target.take_damage(damage)

    def display_status(self):
        print(f"--- {self.name} (Рівень {self.level}) ---")
        print(f"HP: {self.current_hp} / {self._max_hp}")

    def drop_loot(self):
        item_name = random.choice(self.loot_table)
        print(f"{self.name} впустив: {item_name}")
        if item_name == "Мале Зілля Здоров'я":
            return Potion("Мале Зілля Здоров'я", "Відновлює 50 HP", 10, "Common", 1, 101, True, 20, 50)
        elif item_name == "Іржавий Кинджал":
            return Weapon("Іржавий Кинджал", "Слабкий кинджал", 5, "Common", 2, 201, False, 1, 4, "piercing", 1)
        elif item_name == "Золота Монета":
            # просто даємо золото - повертаємо None та гравець отримає гроші
            return None
        return None

    def check_flee(self):
        if self.current_hp < (self._max_hp * self.flee_threshold):
            print(f"{self.name} злякався і намагається втекти!")
            return True
        return False

    def steal_item(self, target_inventory):
        if not target_inventory.is_empty():
            item = target_inventory.get_random_item()
            if item:
                self.stolen_item = item
                target_inventory.remove_item(item.name)
                print(f"{self.name} вкрав {item.name}!")


class Weapon(BaseItem):
    def __init__(self, name, description, value, rarity, weight, item_id, stackable, max_stack, base_damage,
                 damage_type, required_level):
        super().__init__(name, description, value, rarity, weight, item_id, stackable, max_stack)
        self.base_damage = base_damage
        self.damage_type = damage_type
        self.required_level = required_level
        self.durability = 100
        self.max_durability = 100
        self.stat_bonus_str = 0
        self.stat_bonus_dex = 0
        self.special_effect = "none"
        self.upgrade_level = 0
        self.is_two_handed = False

    def use(self, target):
        if self.owner and isinstance(self.owner, Player):
            print(f"{self.owner.name} намагається екіпірувати {self.name}.")
            self.owner.equip_item(self.name)
        else:
            print("Цей предмет неможливо 'використати'. Його треба екіпірувати.")

    def calculate_damage(self, wielder):
        str_bonus = int(wielder.strength * 0.5) if self.stat_bonus_str > 0 else 0
        dex_bonus = int(wielder.dexterity * 0.5) if self.stat_bonus_dex > 0 else 0
        return self.base_damage + str_bonus + dex_bonus

    def repair(self, amount):
        self.durability = min(self.max_durability, self.durability + amount)
        print(f"{self.name} відремонтовано. Поточна міцність: {self.durability}")

    def lose_durability(self, amount):
        self.durability = max(0, self.durability - amount)
        if self.durability == 0:
            print(f"Обережно! {self.name} зламався!")

    def on_hit_effect(self, target):
        if self.special_effect == "fire" and random.randint(1, 100) < 15:
            print(f"Полум'я {self.name} підпалює {target.name}!")
            target.apply_status_effect("burning", 2)


class Potion(BaseItem):
    def __init__(self, name, description, value, rarity, weight, item_id, stackable, max_stack, heal_amount):
        super().__init__(name, description, value, rarity, weight, item_id, stackable, max_stack)
        self.heal_amount = heal_amount
        self.mana_amount = 0
        self.effect_to_apply = "none"
        self.effect_duration = 0
        self.is_drinkable = True
        self.required_level = 1
        self.cooldown_time = 0
        self.crafting_recipe = []
        self.special_flag = "Health"
        self.color = "Red"

    def use(self, target):
        if not target.is_alive:
            print("Неможливо використати на мертвому.")
            return False

        print(f"{target.name} випиває {self.name}...")

        if self.heal_amount > 0:
            target.heal(self.heal_amount)

        if self.mana_amount > 0:
            target._current_mp = min(target._max_mp, target._current_mp + self.mana_amount)
            print(f"{target.name} відновлює {self.mana_amount} MP.")

        if self.effect_to_apply != "none":
            target.apply_status_effect(self.effect_to_apply, self.effect_duration)

        if self.owner and isinstance(self.owner, Player):
            print(f"{self.name} було використано.")
            return True
        return False


# Заповнені раніше пусті класи
class Mage(Player):
    def __init__(self, name):
        super().__init__(name, 1, 90, 120, 6, 8, 18, 6, 9, 10, "Маг")
        self.mana_regen = 5
        self.spell_power = 20

    def cast_fireball(self, target):
        if not self.use_mp(15):
            return
        print(f"{self.name} кидає {Fore.RED}'Вогняну кулю'{Style.RESET_ALL} у {target.name}!")
        roll = roll_dice()
        damage = self.spell_power + int(roll / 2)
        target.take_damage(damage)
        if roll >= 18:
            target.apply_status_effect("burning", 2)
            print(f"{target.name} тепер {Fore.RED}горить!{Style.RESET_ALL}")

    def attack(self, target):
        print(f"{self.name} намагається атакувати магією {target.name}!")
        if roll_dice() >= 8:
            self.cast_fireball(target)
        else:
            print(f"{self.name} невдало націлився і витратив ману дарма.")

    def display_status(self):
        super().display_status()
        print(f"Мана-регенерація: {self.mana_regen}/хід | Сила магії: {self.spell_power}")


class Rogue(Player):
    def __init__(self, name):
        super().__init__(name, 1, 100, 40, 10, 16, 8, 8, 14, 10, "Розбійник")
        self.stealth = True
        self.backstab_bonus = 25

    def backstab(self, target):
        roll = roll_dice()
        if roll >= 12:
            print(f"{self.name} проводить {Fore.MAGENTA}удар у спину{Style.RESET_ALL}!")
            target.take_damage(self.strength + self.backstab_bonus)
        else:
            print("Атака з тіні не вдалася!")

    def attack(self, target):
        print(f"{self.name} робить швидку атаку на {target.name}!")
        if roll_dice() > 10:
            target.take_damage(self.strength)
            # шанс на додатковий удар
            if random.randint(1, 100) <= 40:
                print(f"{self.name} добиває ворога другим ударом!")
                target.take_damage(int(self.strength / 2))
        else:
            print(f"{self.name} промахнувся!")

    def display_status(self):
        super().display_status()
        print(f"Рівень скритності: {'Активна' if self.stealth else 'Вимкнена'}")


class Dragon(BaseEntity):
    def __init__(self, name="Дракон"):
        super().__init__(name, 10, 500, 200, 30, 10, 15, 20, 8, 5)
        self.breath_attack_chance = 30

    def attack(self, target):
        roll = roll_dice()
        if roll >= 15:
            print(f"{self.name} випускає {Fore.RED}вогняне дихання!{Style.RESET_ALL}")
            target.take_damage(50)
        else:
            print(f"{self.name} кусає {target.name}!")
            target.take_damage(25)

    def display_status(self):
        print(f"🔥 {self.name} — HP: {self.current_hp}/{self._max_hp}")


class Armor(BaseItem):
    def __init__(self, name, description, value, rarity, weight, item_id, defense_bonus):
        super().__init__(name, description, value, rarity, weight, item_id, False, 1)
        self.defense_bonus = defense_bonus

    def use(self, target):
        if isinstance(target, Player):
            print(f"{target.name} одягає {self.name}.")
            target.defense += self.defense_bonus
            target.inventory.remove_item(self.name)
        else:
            print("Це броня для гравця, не для монстрів.")


class Quest:
    def __init__(self, title, description, reward_gold, reward_exp):
        self.title = title
        self.description = description
        self.reward_gold = reward_gold
        self.reward_exp = reward_exp
        self.completed = False

    def complete(self, player):
        if not self.completed:
            self.completed = True
            player.gold += self.reward_gold
            player.gain_experience(self.reward_exp)
            print(f"✅ Квест '{self.title}' завершено! Нагорода: {self.reward_gold} золота і {self.reward_exp} досвіду.")
        else:
            print("Цей квест вже виконано.")


class Ability:
    def __init__(self, name, cost_mp, effect):
        self.name = name
        self.cost_mp = cost_mp
        self.effect = effect

    def use(self, caster, target):
        if caster.use_mp(self.cost_mp):
            print(f"{caster.name} використовує {self.name}!")
            self.effect(caster, target)


class Location:
    def __init__(self, name="Невідома локація", description="Тут нічого цікавого."):
        self.name = name
        self.description = description
        self.enemies = []

    def explore(self):
        print(f"Ви оглядаєте місцевість: {self.description}")
        if random.randint(1, 100) > 60:
            print("Ви натрапили на ворога!")
            return Goblin()
        else:
            print("Поки що спокійно.")
            return None


class NPC(BaseEntity):
    def __init__(self, name="Селянин", dialogue="Привіт, подорожній!"):
        super().__init__(name, 1, 40, 0, 3, 4, 2, 1, 5, 5)
        self.dialogue = dialogue

    def talk(self):
        print(f"{self.name} каже: '{self.dialogue}'")

    def attack(self, target):
        print(f"{self.name} безпорадно махає руками... але все ж завдає 1 шкоди!")
        target.take_damage(1)

    def display_status(self):
        print(f"{self.name} виглядає мирно.")


class GameEngine:
    def __init__(self, player):
        self.player = player
        self.current_location = None
        self.game_time = 0
        self.game_state = "initializing"
        self.active_quests = []
        self.global_events = {}
        self.turn_number = 0
        self.combat_log = []
        self.difficulty = "Normal"
        self.is_running = True

    def setup_game(self):
        print("Ласкаво просимо до нашої RPG!")
        self.game_state = "running"
        start_location = Location("Стартова Галявина", "Зелена галявина з невеликими пагорбами.")
        self.current_location = start_location
        print(f"{self.player.name} прибуває у {self.current_location.name}.")
        sword = Weapon("Простий Меч", "Надійний меч", 15, "Common", 5, 202, False, 1, 8, "slashing", 1)
        potion1 = Potion("Мале Зілля Здоров'я", "Відновлює 50 HP", 10, "Common", 1, 101, True, 20, 50)
        potion2 = Potion("Мале Зілля Здоров'я", "Відновлює 50 HP", 10, "Common", 1, 101, True, 20, 50)
        self.player.inventory.add_item(sword)
        self.player.inventory.add_item(potion1)
        self.player.inventory.add_item(potion2)
        # екіпіруємо автоматично якщо можливо
        self.player.equip_item("Простий Меч")
        print("\n--- Початкове налаштування завершено ---")
        self.player.display_status()

    def start_combat(self, enemy):
        self.game_state = "combat"
        self.turn_number = 1

        print(f"\n{Style.BRIGHT}{Fore.RED}!!! БІЙ ПОЧИНАЄТЬСЯ: {self.player.name} проти {enemy.name} !!!{Style.RESET_ALL}\n")

        # основний цикл бою (покроковий)
        while self.player.is_alive and enemy.is_alive:
            print(f"\n--- Хід {self.turn_number} (Гравець) ---")
            self.player.display_status()
            enemy.display_status()
            print("\nОБЕРІТЬ ДІЮ:")
            print("[1] Атакувати (проста атака)")
            if isinstance(self.player, Warrior):
                print(f"[2] Удар Щитом (потр. 30 люті, є {self.player.rage})")
            if isinstance(self.player, Rogue):
                print("[3] Удар з тіні (Backstab)")
            if isinstance(self.player, Mage):
                print("[3] Кинути Вогняну Кулю (15 MP)")
            print("[4] Використати 'Мале Зілля Здоров'я'")
            print("[5] Огляд інвентаря")
            print("[0] Спроба втекти")

            choice = input("Ваш вибір: ").strip()

            if choice == '1':
                self.player.attack(enemy)

            elif choice == '2' and isinstance(self.player, Warrior):
                self.player.shield_bash(enemy)

            elif choice == '3':
                if isinstance(self.player, Rogue):
                    self.player.backstab(enemy)
                elif isinstance(self.player, Mage):
                    self.player.cast_fireball(enemy)
                else:
                    print("Невірна команда.")

            elif choice == '4':
                if not self.use_potion_in_combat():
                    print("Ви не використали зілля.")

            elif choice == '5':
                self.player.inventory.list_items()
                sub = input("Введіть назву предмета, щоб використати/екіпірувати (або Enter): ").strip()
                if sub:
                    item_obj = self.player.inventory.find_item(sub)
                    if item_obj:
                        if isinstance(item_obj, Potion):
                            if item_obj.use(self.player):
                                self.player.inventory.remove_item(item_obj.name)
                        elif isinstance(item_obj, Weapon):
                            self.player.equip_item(item_obj.name)
                        elif isinstance(item_obj, Armor):
                            self.player.equip_item(item_obj.name)
                        else:
                            print(f"{item_obj.name} не можна використати зараз.")
                    else:
                        print(f"Предмет '{sub}' не знайдено.")
                else:
                    print("Повертаємось до бою.")

            elif choice == '0':
                # перевірка втечі
                escape_roll = roll_dice()
                if escape_roll + int(self.player.agility / 2) > 12:
                    print(f"{self.player.name} успішно втікає!")
                    break
                else:
                    print(f"Втеча не вдалася! {enemy.name} готується до атаки.")

            else:
                print("Невірна команда. Ви вагаєтесь і пропускаєте хід.")

            # перевіряємо стан ворога
            if not enemy.is_alive:
                break

            # хід ворога
            print(f"\n--- Хід {self.turn_number} (Ворог: {enemy.name}) ---")
            if enemy.check_flee():
                print(f"{enemy.name} втік!")
                break

            # ворог атакує (покроково)
            enemy.attack(self.player)

            # тривалість ефектів (мінус 1)
            self._process_status_effects(self.player)
            self._process_status_effects(enemy)

            self.turn_number += 1

            if self.player.is_alive:
                input("\n[Натисніть Enter для наступного ходу...]")

        self.end_combat(enemy)

    def _process_status_effects(self, entity):
        new_effects = []
        for eff in entity.status_effects:
            eff["duration"] -= 1
            if eff["duration"] > 0:
                new_effects.append(eff)
                # приклад: burning завдає шкоди кожен хід
                if eff["name"] == "burning":
                    print(f"{entity.name} горить і отримує 5 шкоди від горіння.")
                    entity.take_damage(5)
            else:
                print(f"Ефект '{eff['name']}' на {entity.name} завершився.")
        entity.status_effects = new_effects

    def use_potion_in_combat(self):
        potion_to_use = self.player.inventory.find_item("Мале Зілля Здоров'я")
        if not potion_to_use:
            print("У вас немає 'Малого Зілля Здоров'я'!")
            return False
        if potion_to_use.use(self.player):
            self.player.inventory.remove_item(potion_to_use.name)
            return True
        print("Не вдалося використати зілля.")
        return False

    def end_combat(self, enemy):
        self.game_state = "running"
        if self.player.is_alive and not enemy.is_alive:
            print(f"\n{self.player.name} переміг {enemy.name}!")
            self.player.gain_experience(enemy.experience_reward)
            loot = enemy.drop_loot()
            if loot:
                self.player.inventory.add_item(loot)
            else:
                # шанс дати золото
                gold_found = random.randint(0, 20)
                if gold_found > 0:
                    self.player.gold += gold_found
                    print(f"Ви знайшли {gold_found} золота на тілі ворога.")
        elif not self.player.is_alive:
            print("\nГРУ ЗАВЕРШЕНО. Вас перемогли.")
            self.is_running = False
        else:
            print(f"\nБій завершено.")

    def main_loop(self):
        self.setup_game()

        while self.is_running:
            if not self.player.is_alive:
                self.is_running = False
                continue

            print("\n" + "=" * 30)
            print(f"Ви у локації: {self.current_location.name}")
            print("Що робимо?")
            print("[1] Шукати бій з Гобліном")
            print("[2] Дослідити локацію")
            print("[3] Показати мій статус")
            print("[4] Відкрити інвентар")
            print("[5] (ДЕМО) Використати метод get_tooltip меча")
            print("[6] (ДЕМО) Спроба крадіжки (створити нового гобліна)")
            print("[0] Вийти з гри")

            choice = input("Ваш вибір: ").strip()

            if choice == '1':
                print("Ви вирушаєте на пошуки пригод...")
                goblin = Goblin("Спритний Гоблін")
                self.start_combat(goblin)

            elif choice == '2':
                enemy = self.current_location.explore()
                if enemy:
                    self.start_combat(enemy)

            elif choice == '3':
                self.player.display_status()

            elif choice == '4':
                self.player.inventory.list_items()
                item_name = input("Введіть назву предмета, щоб використати/екіпірувати (або Enter): ").strip()
                if item_name:
                    item_obj = self.player.inventory.find_item(item_name)
                    if item_obj:
                        if isinstance(item_obj, Potion):
                            if item_obj.use(self.player):
                                self.player.inventory.remove_item(item_obj.name)
                        elif isinstance(item_obj, Weapon) or isinstance(item_obj, Armor):
                            self.player.equip_item(item_obj.name)
                        else:
                            print(f"{item_obj.name} не можна використати зараз.")
                    else:
                        print(f"Предмет '{item_name}' не знайдено.")

            elif choice == '5':
                weapon = self.player.equipment.get("weapon")
                if weapon:
                    print(weapon.get_tooltip())
                else:
                    print("У вас немає зброї в руках.")

            elif choice == '6':
                print("Раптом з'являється злодій!")
                goblin_thief = Goblin("Гоблін-Злодій")
                goblin_thief.steal_item(self.player.inventory)
                self.player.inventory.list_items()

            elif choice == '0':
                print(f"До зустрічі, {self.player.name}!")
                self.is_running = False

            else:
                print("Невідома команда. Спробуйте ще раз.")

        print("\n--- Гра-демонстрація завершена ---")


if __name__ == "__main__":
    # Приклад створення персонажа. Можна змінити Warrior -> Mage / Rogue.
    hero = Warrior(name="Андрюха")
    game = GameEngine(player=hero)
    game.main_loop()
