# n – число каналов в СМО;

# λ – интенсивность поступления в СМО заявок;

# μ– интенсивность обслуживания заявок;

# ρ = λ/μ – коэффициент загрузки СМО;

# m – число мест в очереди

# habr, Какая очередь быстрее: https://habr.com/ru/post/107560/


import numpy as np
import math 

def calculate_basic_probabilities(_lambda, _mu, _n, _m):
    """Рассчет базовых вероятностей состояний системы"""
    _p = float(_lambda / _mu)
    
    # Функции-помощники
    fact = lambda n: math.factorial(n)
    pi = lambda p, i: (p**i) / fact(i)
    
    # Вероятность состояний с 1 по n (без очереди)
    p1_n_prob = lambda p0, p, i: pi(p, i) * p0
    
    # Вероятность состояний с n+1 по n+m (с очередью)
    def pn_m_prob(p0, n, p, i):
        if p != n:
            return pi(p, n) * ((p**i) / (n**i)) * p0
        else:
            return (n**n / fact(n)) * p0
    
    # Сумма для знаменателя p0
    if _p != _n:
        _pmm = (1 - (_p / _n)**_m) / (1 - (_p / _n))
    else:
        _pmm = _m
    
    _pm = (_p / _n) * pi(_p, _n) * _pmm
    
    # Вычисление p0
    pn = 0
    for k in range(1, _n + 1):
        pn += pi(_p, k)
    p0 = (1 + pn + _pm)**(-1)
    
    # Вероятность состояний с 1 по n
    p1n = 0
    for k in range(1, _n + 1):
        p1n += p1_n_prob(p0, _p, k)
    
    # Вероятность состояний с очередью
    pn1_m = 0
    for k in range(1, _m + 1):
        pn1_m += pn_m_prob(p0, _n, _p, k)
    
    # Вероятность отказа
    p_reject = (_p**(_n + _m)) / ((_n**_m) * fact(_n)) * p0 if _m >= 0 else 0
    
    return {
        'p0': p0,
        'p1n': p1n,
        'pn1_m': pn1_m,
        'p_reject': p_reject,
        'rho': _p
    }

def calculate_performance_metrics(_lambda, _mu, _n, _m, probs):
    """Расчет показателей эффективности СМО"""
    _p = probs['rho']
    p0 = probs['p0']
    p_reject = probs['p_reject']
    
    fact = lambda n: math.factorial(n)
    
    # Относительная пропускная способность
    Q = 1 - p_reject
    
    # Средняя длина очереди
    if _p != _n:
        Lq = (_p**(_n + 1) / (_n * fact(_n))) * \
             ((1 - (_p / _n)**_m) / ((1 - (_p / _n))**2)) * \
             (1 + _m * (1 - (_p / _n))) * p0
    else:
        Lq = (_n**_n / fact(_n)) * (_m * (_m + 1) / 2) * p0
    
    # Абсолютная пропускная способность
    A = _lambda * Q
    
    # Среднее число обслуживаемых заявок
    Ls = A / _mu
    
    # Среднее число заявок в системе
    L = Ls + Lq
    
    # Среднее время пребывания в системе
    W = Lq / _lambda + Q / _mu
    
    return {
        'Q': Q,
        'A': A,
        'Lq': Lq,
        'Ls': Ls,
        'L': L,
        'W': W
    }

def calculate_min_channels(_lambda, _mu, max_queue, max_queue_prob=None, 
                          max_reject_prob=None, max_system_load=0.95):
    """
    Определение минимального количества каналов n для выполнения условий
    
    Параметры:
    ----------
    _lambda : float
        Интенсивность входящего потока
    _mu : float
        Интенсивность обслуживания
    max_queue : int
        Максимальная допустимая длина очереди
    max_queue_prob : float, optional
        Максимальная допустимая вероятность нахождения в очереди
    max_reject_prob : float, optional
        Максимальная допустимая вероятность отказа
    max_system_load : float, optional
        Максимальная допустимая загрузка системы (по умолчанию 0.95)
    
    Возвращает:
    -----------
    dict
        Результаты расчета для оптимального n
    """
    _p = _lambda / _mu
    
    # Минимальное количество каналов по условию загрузки
    min_n_by_load = int(math.ceil(_p / max_system_load))
    n = max(min_n_by_load, 1)
    
    found = False
    results = []
    
    # Поиск оптимального количества каналов
    while not found and n <= 50:  # Ограничиваем поиск 50 каналами
        probs = calculate_basic_probabilities(_lambda, _mu, n, max_queue)
        metrics = calculate_performance_metrics(_lambda, _mu, n, max_queue, probs)
        
        # Проверка условий
        conditions_met = True
        
        # Проверка вероятности нахождения в очереди (если задано)
        if max_queue_prob is not None:
            queue_prob = probs['pn1_m']
            if queue_prob > max_queue_prob:
                conditions_met = False
        
        # Проверка вероятности отказа (если задано)
        if max_reject_prob is not None:
            if probs['p_reject'] > max_reject_prob:
                conditions_met = False
        
        # Проверка средней длины очереди
        if metrics['Lq'] > max_queue:
            conditions_met = False
        
        results.append({
            'n': n,
            'system_load': _p / n,
            'Lq': metrics['Lq'],
            'queue_prob': probs['pn1_m'],
            'reject_prob': probs['p_reject'],
            'conditions_met': conditions_met,
            'metrics': metrics,
            'probs': probs
        })
        
        if conditions_met:
            found = True
        else:
            n += 1
    
    # Выбор оптимального результата
    if found:
        optimal = results[-1]
    else:
        # Если не нашли подходящее n, берем последнее рассчитанное
        optimal = results[-1] if results else None
        print(f"Предупреждение: Не найдено n, удовлетворяющее всем условиям. Используется n={optimal['n']}")
    
    return optimal, results

def format_results(_lambda, _mu, _n, _m, probs, metrics):
    """Форматирование результатов для красивого вывода"""
    result_lines = []
    
    result_lines.append("=" * 60)
    result_lines.append("ХАРАКТЕРИСТИКИ СМО (МНОГОКАНАЛЬНАЯ С ОЧЕРЕДЬЮ)")
    result_lines.append("=" * 60)
    
    result_lines.append("\nПАРАМЕТРЫ СИСТЕМЫ:")
    result_lines.append(f"  λ (интенсивность поступления) = {_lambda:.4f}")
    result_lines.append(f"  μ (интенсивность обслуживания) = {_mu:.4f}")
    result_lines.append(f"  ρ = λ/μ = {probs['rho']:.4f}")
    result_lines.append(f"  n (число каналов) = {_n}")
    result_lines.append(f"  m (макс. длина очереди) = {_m}")
    result_lines.append(f"  ρ/n (загрузка канала) = {probs['rho']/_n:.4f}")
    
    result_lines.append("\nВЕРОЯТНОСТИ СОСТОЯНИЙ:")
    result_lines.append(f"  P₀ (система свободна) = {probs['p0']:.6f}")
    result_lines.append(f"  P₁-ₙ (занято 1-{_n} каналов, очереди нет) = {probs['p1n']:.6f}")
    result_lines.append(f"  Pₙ₊₁-ₙ₊ₘ (есть очередь 1-{_m} заявок) = {probs['pn1_m']:.6f}")
    result_lines.append(f"  Pₒₜₖ (вероятность отказа) = {probs['p_reject']:.6f}")
    result_lines.append(f"  Проверка (сумма вероятностей) = {probs['p0'] + probs['p1n'] + probs['pn1_m'] + probs['p_reject']:.6f}")
    
    result_lines.append("\nПОКАЗАТЕЛИ ЭФФЕКТИВНОСТИ:")
    result_lines.append(f"  Q (относительная пропускная способность) = {metrics['Q']:.6f}")
    result_lines.append(f"  A (абсолютная пропускная способность) = {metrics['A']:.6f}")
    result_lines.append(f"  Lq (средняя длина очереди) = {metrics['Lq']:.6f}")
    result_lines.append(f"  Ls (среднее число обслуживаемых заявок) = {metrics['Ls']:.6f}")
    result_lines.append(f"  L (среднее число заявок в системе) = {metrics['L']:.6f}")
    result_lines.append(f"  W (среднее время в системе) = {metrics['W']:.6f}")
    
    result_lines.append("\nДОПОЛНИТЕЛЬНЫЕ ХАРАКТЕРИСТИКИ:")
    result_lines.append(f"  Среднее время ожидания в очереди: {metrics['Lq']/_lambda:.6f}")
    result_lines.append(f"  Среднее время обслуживания: {1/_mu:.6f}")
    result_lines.append(f"  Коэффициент использования системы: {1 - probs['p0']:.6f}")
    
    return "\n".join(result_lines)

def print_channel_search_results(optimal, all_results):
    """Вывод результатов поиска оптимального количества каналов"""
    print("\n" + "=" * 80)
    print("ПОИСК ОПТИМАЛЬНОГО КОЛИЧЕСТВА КАНАЛОВ")
    print("=" * 80)
    
    if optimal:
        print(f"\nОптимальное количество каналов: n = {optimal['n']}")
        print(f"Загрузка системы: ρ/n = {optimal['system_load']:.4f}")
        print(f"Средняя длина очереди: Lq = {optimal['metrics']['Lq']:.4f}")
        print(f"Вероятность нахождения в очереди: {optimal['queue_prob']:.6f}")
        print(f"Вероятность отказа: {optimal['reject_prob']:.6f}")
        
        if optimal['conditions_met']:
            print("\n✓ Все условия выполнены!")
        else:
            print("\n⚠ Не все условия выполнены!")
    
    print("\nИстория поиска:")
    print("-" * 80)
    print(f"{'n':>3} | {'ρ/n':>8} | {'Lq':>10} | {'P(очередь)':>12} | {'P(отказ)':>10} | Условия")
    print("-" * 80)
    
    for r in all_results:
        status = "✓" if r['conditions_met'] else "✗"
        print(f"{r['n']:3d} | {r['system_load']:8.4f} | {r['Lq']:10.4f} | "
              f"{r['queue_prob']:12.6f} | {r['reject_prob']:10.6f} | {status}")

# Пример использования всех функций
def main():
    # Пример 1: Расчет для заданных параметров
    print("ПРИМЕР 1: Расчет характеристик СМО")
    print("-" * 60)
    
    _lambda = 10.0  # интенсивность поступления
    _mu = 4.0       # интенсивность обслуживания
    _n = 3          # количество каналов
    _m = 5          # максимальная длина очереди
    
    # Расчет базовых вероятностей
    probs = calculate_basic_probabilities(_lambda, _mu, _n, _m)
    
    # Расчет показателей эффективности
    metrics = calculate_performance_metrics(_lambda, _mu, _n, _m, probs)
    
    # Форматированный вывод
    print(format_results(_lambda, _mu, _n, _m, probs, metrics))
    
    # Пример 2: Поиск оптимального количества каналов
    print("\n\n" + "=" * 80)
    print("ПРИМЕР 2: Определение необходимого количества каналов")
    print("-" * 80)
    
    max_queue_length = 3  # максимальная допустимая длина очереди
    max_queue_prob = 0.2  # максимальная вероятность нахождения в очереди
    max_reject_prob = 0.05  # максимальная вероятность отказа
    
    optimal, all_results = calculate_min_channels(
        _lambda=_lambda,
        _mu=_mu,
        max_queue=max_queue_length,
        max_queue_prob=max_queue_prob,
        max_reject_prob=max_reject_prob
    )
    
    print_channel_search_results(optimal, all_results)
    
    # Вывод подробных результатов для оптимального n
    if optimal:
        print("\n\nПодробные характеристики для оптимальной конфигурации:")
        print("-" * 60)
        print(format_results(_lambda, _mu, optimal['n'], max_queue_length, 
                            optimal['probs'], optimal['metrics']))

if __name__ == "__main__":
    main()

