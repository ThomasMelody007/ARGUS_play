"""Original ARGUS Play sports arcade."""
import time
from argus_play.gestures import Gesture
from argus_play.rules import Match, bowl_score, golf_score, tennis_score
from argus_play.history import save_match, read_history


def main():
    import pygame
    pygame.init()
    screen = pygame.display.set_mode((1000, 680))
    pygame.display.set_caption('ARGUS Play')
    font = pygame.font.SysFont('segoeui', 25)
    large = pygame.font.SysFont('segoeui', 52, bold=True)
    clock = pygame.time.Clock()
    blue, white, muted = (62, 175, 235), (236, 246, 255), (145, 170, 191)
    game, players, match, camera = 'bowling', 1, None, None
    message, aim, power, origin, pose = 'Camera off', .5, .5, None, None
    buttons = []
    gesture = Gesture()
    running = True

    def text(value, x, y, color=white, big=False):
        screen.blit((large if big else font).render(str(value), True, color), (x, y))

    def button(value, rect, action, selected=False):
        box = pygame.Rect(rect)
        pygame.draw.rect(screen, blue if selected else (29, 47, 68), box, border_radius=12)
        text(value, box.x + 15, box.y + 12)
        buttons.append((box, action))

    def start():
        nonlocal match, origin
        match, origin = Match(players=players, game=game), None
        gesture.reset()

    def toggle_camera():
        nonlocal camera, message
        if camera:
            camera.close()
            camera, message = None, 'Camera off'
        else:
            try:
                from argus_play.tracking import CameraTracker
                camera = CameraTracker()
                message = 'Camera on: keep shoulders and right wrist visible'
            except Exception as exc:
                message = str(exc)

    def shoot():
        nonlocal message
        if match and not match.finished:
            score = {'bowling': bowl_score, 'golf': golf_score, 'tennis': tennis_score}[game](aim, power)
            player = match.turn + 1
            match.award(score)
            if match.finished:
                try:
                    save_match(game, match.scores)
                except OSError:
                    pass  # Gameplay continues if local storage is unavailable.
            message = f'Player {player} scored {score}'

    while running:
        clock.tick(30)
        previous = buttons[:]
        buttons.clear()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: match = None
                elif event.key == pygame.K_c: toggle_camera()
                elif event.key == pygame.K_SPACE: shoot()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, action in previous:
                    if rect.collidepoint(event.pos):
                        action()
                        break
        if camera:
            try:
                poses = camera.read()
                pose = poses[0] if poses else None
                if pose and match and not match.finished:
                    aim = max(0, min(1, pose.wrist_x))
                    fired = gesture.update(pose.y, pose.wrist_y, time.monotonic())
                    if gesture.peak:
                        power = min(1, gesture.peak * 2.3)
                    if fired is not None:
                        power = fired
                        shoot()
                elif not pose:
                    gesture.reset()
            except Exception as exc:
                camera.close()
                camera, pose, message = None, None, f'Camera disconnected: {exc}'
        elif match and not match.finished:
            keys = pygame.key.get_pressed()
            aim = max(0, min(1, aim + (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * .02))
            power = max(.1, min(1, power + (keys[pygame.K_UP] - keys[pygame.K_DOWN]) * .02))
        screen.fill((11, 21, 35))
        text('ARGUS PLAY', 42, 25, blue)
        text('C: camera    Esc: menu', 710, 27, muted)
        pygame.draw.line(screen, (40, 61, 82), (40, 76), (960, 76), 2)
        if match is None:
            text('Move. Aim. Play.', 50, 105, big=True)
            text('Select sport', 50, 220)
            recent = read_history()[-1:]
            if recent:
                text(f'Last match: {recent[0]["game"].title()} {recent[0]["scores"]}', 50, 180, muted)
            for i, name in enumerate(('bowling', 'golf', 'tennis')):
                def select_game(n=name):
                    nonlocal game
                    game = n
                button(name.title(), (50 + i * 230, 270, 210, 58), select_game, game == name)
            text('Players', 50, 370)
            for i in (1, 2):
                def select_players(n=i):
                    nonlocal players
                    players = n
                button(f'{i} Player' + ('s' if i == 2 else ''), (50 + (i-1)*230, 420, 210, 58), select_players, players == i)
            button('Start', (50, 535, 210, 58), start, True)
            button('Toggle camera', (280, 535, 230, 58), toggle_camera)
            text(message[:70], 50, 620, muted)
        else:
            text(game.title(), 50, 100, big=True)
            for i, score in enumerate(match.scores):
                text(f'Player {i+1}: {score}', 55 + i*245, 175, blue if i == match.turn else muted)
            text(f'Round {min(match.rounds+1, 5)} / 5', 780, 175, muted)
            pygame.draw.rect(screen, (28, 46, 66), (42, 232, 916, 310), border_radius=18)
            if game == 'bowling':
                pygame.draw.polygon(screen, (89, 78, 69), [(420, 242), (580, 242), (845, 527), (155, 527)])
                for x in range(460, 541, 20): pygame.draw.circle(screen, white, (x, 272), 7)
                pygame.draw.circle(screen, blue, (int(155 + 690*aim), 505), 17)
            elif game == 'golf':
                pygame.draw.ellipse(screen, (39, 115, 87), (110, 265, 780, 245))
                for radius in (95, 60, 25): pygame.draw.circle(screen, white, (500, 380), radius, 2)
                pygame.draw.circle(screen, blue, (int(110 + 780*aim), 476), 15)
            else:
                pygame.draw.rect(screen, (35, 103, 137), (120, 255, 760, 270))
                pygame.draw.rect(screen, white, (120, 255, 760, 270), 3)
                pygame.draw.line(screen, white, (500, 255), (500, 525), 3)
                pygame.draw.circle(screen, blue, (int(120 + 760*aim), 485), 16)
            text(f'Aim {int(aim*100)}%     Power {int(power*100)}%', 50, 560)
            if match.finished:
                result = 'Draw!' if match.winner == -1 else f'Player {match.winner+1} wins!'
                text(result, 50, 610, blue)
                button('Play again', (770, 598, 190, 55), start, True)
            else:
                text(f'Player {match.turn+1}: raise then lower hand, or press Space', 50, 609, muted)
                button('Shoot', (795, 590, 165, 60), shoot, True)
            text('Tracking' if pose else message[:32], 640, 105, muted)
        pygame.display.flip()
    if camera: camera.close()
    pygame.quit()

if __name__ == '__main__':
    main()
