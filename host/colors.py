import colorsys

BACKUP_COLOR = (0, 255, 251)
COLOR_GROUPS = 18
ORANGE_WEIGHT = 0.35
LEAST_BRIGHTNESS = 0.35


def brightness(color):
    red, green, blue = [(part / 255) ** 2.2 for part in color]
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def group_pixels(picture):
    groups = [[] for number in range(COLOR_GROUPS)]
    for y in range(picture.height):
        for x in range(picture.width):
            red, green, blue = picture.getpixel((x, y))
            hue, strength, light = colorsys.rgb_to_hsv(red / 255, green / 255, blue / 255)
            if strength < 0.1 or light < 0.15:
                continue
            weight = strength * light
            if 0.02 < hue < 0.13:
                weight = weight * ORANGE_WEIGHT
            groups[int(hue * COLOR_GROUPS) % COLOR_GROUPS].append((weight, red, green, blue))
    return groups


def total_weight(group):
    return sum(pixel[0] for pixel in group)


def average_color(group):
    color = []
    for part in (1, 2, 3):
        total = sum(pixel[0] * pixel[part] for pixel in group)
        color.append(int(total / total_weight(group)))
    return tuple(color)


def brighten(color):
    red, green, blue = color
    hue, light, strength = colorsys.rgb_to_hls(red / 255, green / 255, blue / 255)
    strength = max(strength, 0.75)
    while brightness(color) < LEAST_BRIGHTNESS and light < 0.95:
        light += 0.01
        color = tuple(int(part * 255) for part in colorsys.hls_to_rgb(hue, light, strength))
    return color


def pick_color(cover):
    small = cover.resize((60, 60))
    groups = group_pixels(small)

    colored_pixels = sum(len(group) for group in groups)
    if colored_pixels < 60 * 60 * 0.04:
        return BACKUP_COLOR

    strongest = max(groups, key=total_weight)
    return brighten(average_color(strongest))


def soften(color):
    return tuple((part + 200) // 2 for part in color)


def change_tone(color, light, most_strength):
    red, green, blue = color
    hue, old_light, strength = colorsys.rgb_to_hls(red / 255, green / 255, blue / 255)
    strength = min(strength, most_strength)
    return tuple(int(part * 255) for part in colorsys.hls_to_rgb(hue, light, strength))


def get_hue(color):
    red, green, blue = color
    return colorsys.rgb_to_hsv(red / 255, green / 255, blue / 255)[0]


def get_hue_difference(first, second):
    difference = abs(get_hue(first) - get_hue(second))
    return min(difference, 1 - difference)


def match_screen(color):
    red = color[0] // 8 * 8
    green = color[1] // 4 * 4
    blue = color[2] // 8 * 8
    choices = []
    for new_red in (red, red + 8):
        for new_green in (green, green + 4):
            for new_blue in (blue, blue + 8):
                choices.append((new_red, new_green, new_blue))
    return min(choices, key=lambda choice: get_hue_difference(choice, color))


def make_background(color):
    return match_screen(change_tone(color, 0.085, 0.55))


def make_bar_background(color):
    return change_tone(color, 0.22, 0.4)
