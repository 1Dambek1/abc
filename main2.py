# Квантование изображения — input() / print()
import math

def read_row_of_floats(w):
    toks = []
    while len(toks) < w:
        try:
            line = input()
        except EOFError:
            break
        if not line:
            continue
        parts = line.strip().split()
        for p in parts:
            if len(toks) < w:
                try:
                    toks.append(float(p))
                except:
                    pass
    if len(toks) < w:
        toks += [0.0] * (w - len(toks))
    return toks

def format_float(x):
    # гарантируем отсутствие scientific notation
    if x != x:
        x = 0.0
    if x < 0.0:
        x = 0.0
    if x > 1.0:
        x = 1.0
    return '{:.10f}'.format(x)

def main():
    # чтение h, w
    first = []
    while not first:
        try:
            first = input().strip().split()
        except EOFError:
            return
    while len(first) < 2:
        # если n и m разделены по строкам
        try:
            more = input().strip().split()
            first += more
        except EOFError:
            break
    h = int(float(first[0])); w = int(float(first[1]))

    # читаем картинку
    img = []
    flat = []
    for _ in range(h):
        row = read_row_of_floats(w)
        img.append(row)
        flat.extend(row)

    total_pixels = h * w
    if total_pixels == 0:
        print(1)
        print(format_float(0.0))
        return

    # особый случай: все пиксели одинаковые -> d = 1
    first_val = flat[0]
    all_same = all(abs(x - first_val) <= 1e-12 for x in flat)
    if all_same:
        d = 1
        print(d)
        print(format_float(first_val))
        for _ in range(h):
            print(' '.join('1' for __ in range(w)))
        return

    # выбираем d (можно поменять стратегию выбора)
    d = min(256, max(1, int(round(math.sqrt(total_pixels)))))
    if d < 1:
        d = 1
    if d > 256:
        d = 256

    # гистограмма по bins бинам
    bins = 4096
    counts = [0] * bins
    for v in flat:
        iv = int(v * bins)
        if iv < 0: iv = 0
        if iv >= bins: iv = bins - 1
        counts[iv] += 1
    total_count = sum(counts)
    # подготовка центров бинов
    bin_centers = [ (i + 0.5) / bins for i in range(bins) ]

    # начальные центры: по квантилям
    cum = [0] * bins
    s = 0
    for i in range(bins):
        s += counts[i]
        cum[i] = s
    centroids = []
    if total_count == 0:
        # на всякий случай (вообще не происходит)
        centroids = [0.5] * d
    else:
        for k in range(d):
            target = (k + 0.5) * total_count / d
            # находим первый бин, где cum >= target
            lo = 0
            hi = bins - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if cum[mid] >= target:
                    hi = mid
                else:
                    lo = mid + 1
            centroids.append(bin_centers[lo])

    # k-means по бинам с весами
    max_iters = 50
    for it in range(max_iters):
        # аккумулируем суммы для новых центров
        sums = [0.0] * d
        cnts = [0] * d
        # для каждого бина с ненулевым count находим ближайший центр
        for i in range(bins):
            c = counts[i]
            if c == 0:
                continue
            v = bin_centers[i]
            # найти ближайший центр (линейный перебор по d — d <= 256)
            best_j = 0
            best_dist = abs(v - centroids[0])
            for j in range(1, d):
                dist = abs(v - centroids[j])
                if dist < best_dist:
                    best_dist = dist
                    best_j = j
            sums[best_j] += v * c
            cnts[best_j] += c
        shift = 0.0
        for j in range(d):
            if cnts[j] > 0:
                newc = sums[j] / cnts[j]
                shift += abs(newc - centroids[j])
                centroids[j] = newc
            else:
                # пустой кластер: попробуем взять самый частый неприписанный бин
                # либо оставить как есть
                pass
        if shift < 1e-9:
            break

    # убеждаемся, что центры в [0,1]
    for j in range(d):
        if centroids[j] < 0.0: centroids[j] = 0.0
        if centroids[j] > 1.0: centroids[j] = 1.0

    # Вывод d и центров
    print(d)
    print(' '.join(format_float(c) for c in centroids))

    # теперь строим сжатую матрицу: для каждого пикселя ближайший центр -> индекс 1..d
    # Для ускорения можно запомнить для каждого бина ближайший индекс
    bin_to_cluster = [0] * bins
    for i in range(bins):
        v = bin_centers[i]
        best_j = 0
        best_dist = abs(v - centroids[0])
        for j in range(1, d):
            dist = abs(v - centroids[j])
            if dist < best_dist:
                best_dist = dist
                best_j = j
        bin_to_cluster[i] = best_j + 1  # +1 чтобы индексы были 1..d

    for i in range(h):
        row = img[i]
        out_idx = []
        for v in row:
            bi = int(v * bins)
            if bi < 0: bi = 0
            if bi >= bins: bi = bins - 1
            out_idx.append(str(bin_to_cluster[bi]))
        print(' '.join(out_idx))

if __name__ == '__main__':
    main()
