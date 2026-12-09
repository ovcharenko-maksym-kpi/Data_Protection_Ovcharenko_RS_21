# LW 4: Hacking at RobberCity

Злам трикрокового XOR-протоколу обміну (схема Shamir three-pass з XOR замість комутативного шифру) за трьома перехопленими повідомленнями.

## Протокол
Аліса і Боб мають власні секретні ключі $K_a$ і $K_b$ довжиною з повідомлення $M$:
1. Аліса -> Боб: $C_1 = M \oplus K_a$
2. Боб -> Аліса: $C_2 = C_1 \oplus K_b = M \oplus K_a \oplus K_b$
3. Аліса -> Боб: $C_3 = C_2 \oplus K_a = M \oplus K_b$, Боб знімає $K_b$ і отримує $M$.

## Злам
XOR комутативний і $K \oplus K = 0$, тому ключі вилучаються з перехоплених даних без жодного перебору:
- $C_2 \oplus C_3 = (M \oplus K_a \oplus K_b) \oplus (M \oplus K_b) = K_a$
- $K_a \oplus C_1 = K_a \oplus M \oplus K_a = M$

Отримані байти $M$ декодуються як ASCII.

## Файли
- `cg_main.py` - рішення для CodinGame (зчитування зі `stdin`).
- `main.py` - автономна версія з `assert` тестами (приклад з умови і імітація обміну з випадковими ключами).

## Запуск
```bash
python3 main.py
```

## Результат на CodinGame (100%)
![CodinGame Report](coding_games_res_0.png)
![CodinGame Report](coding_games_res_1.png)
