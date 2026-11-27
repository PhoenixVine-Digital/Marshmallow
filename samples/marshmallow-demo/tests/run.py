#!/usr/bin/env python3
"""The engine's test runner.

    python tests/run.py                 unit tests, then every golden picture
    python tests/run.py unit            only the unit tests (the animation maths, inverse kinematics, voxel world, loaders: src/main/hc/Tests.hotc)
    python tests/run.py golden [names]  only the golden pictures (all, or the ones named)
    python tests/run.py perf            frame times against tests/perf_baseline.json
    python tests/run.py golden --update          take new golden pictures (after a change you meant to make)
    python tests/run.py perf --update            take a new frame time baseline

A golden test runs a demo with fixed time and takes a picture (ENGINE_SNAPSHOT) and compares it with tests/golden/<name>.png. They are pictures from this machine's graphics
card, so a different card or driver may differ in a few pixels: the tolerances are loose enough for noise (a few pixels a fraction of a colour step off) and tight enough to
catch a thing drawn in the wrong place, a missing effect, a wrong colour. A failing comparison writes tests/out/<name>.png and tests/out/<name>_diff.png (the differing pixels
in red, over a dimmed copy of the picture).

Exit code 0 if everything passed, 1 if not. Standard library only."""
import json, os, shutil, struct, subprocess, sys, tempfile, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.abspath(os.path.join(HERE, '..'))
HF = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', 'HarmonicFoundry'))
GOLDEN = os.path.join(HERE, 'golden')
OUT = os.path.join(HERE, 'out')
BASELINE = os.path.join(HERE, 'perf_baseline.json')
GRADLEW = 'gradlew.bat' if os.name == 'nt' else 'gradlew'


def gradle(project):
    """the Gradle wrapper of a project, by its full path"""
    return os.path.join(project, GRADLEW)

# name: (project, environment, snapshot frame, share of pixels allowed to differ, mean difference allowed)
GOLDEN_CASES = {
    'starter': (MM, {'MARSHMALLOW_STARTER': '1'}, 40, 0.006, 1.5),
    'starter_robot': (MM, {'MARSHMALLOW_STARTER': '1', 'MODEL': 'assets/models/robot.bbmodel', 'MODEL_HEIGHT': '3'}, 30, 0.006, 1.5),
    'showcase': (MM, {'MARSHMALLOW_SHOWCASE': '1'}, 120, 0.01, 2.0),
    'showcase_fx': (MM, {'MARSHMALLOW_SHOWCASE': '1', 'MARSHMALLOW_SSAO': '1', 'MARSHMALLOW_BLOOM': '1'}, 120, 0.01, 2.0),
    'starter_glass': (MM, {'MARSHMALLOW_STARTER': '1', 'MODEL': 'assets/models/glass.glb', 'MODEL_HEIGHT': '3'}, 30, 0.006, 1.5),
    'starter_bumpy': (MM, {'MARSHMALLOW_STARTER': '1', 'MODEL': 'assets/models/bumpy.glb', 'MODEL_HEIGHT': '3'}, 30, 0.006, 1.5),
    'starter_forest': (MM, {'MARSHMALLOW_STARTER': '1', 'FOREST': '600'}, 30, 0.006, 1.5),
    'starter_pointshadow': (MM, {'MARSHMALLOW_STARTER': '1', 'POINTSHADOW': '1'}, 30, 0.006, 1.5),
    'starter_hemisphere': (MM, {'MARSHMALLOW_STARTER': '1', 'AMBIENT': '1'}, 30, 0.006, 1.5),
    'music': (MM, {'MARSHMALLOW_MUSIC': '1'}, 20, 0.01, 2.0),
    'viewer': (MM, {'MARSHMALLOW_VIEWER': 'assets/models/bumpy.glb', 'MARSHMALLOW_MUTE': '1'}, 200, 0.02, 3.0),
    'level1': (MM, {'MARSHMALLOW_FOLLOW': '1', 'MARSHMALLOW_MUTE': '1'}, 90, 0.02, 3.0),
    'voxels': (MM, {'MARSHMALLOW_VOXELS': '1', 'MARSHMALLOW_FOLLOW': '1', 'MARSHMALLOW_MUTE': '1'}, 90, 0.02, 3.0),
    'ui_demo': (MM, {'MARSHMALLOW_UI': '1', 'MARSHMALLOW_MUTE': '1'}, 60, 0.02, 3.0),
    'pause': (MM, {'MARSHMALLOW_AUTOPAUSE_FRAME': '40', 'MARSHMALLOW_MUTE': '1'}, 70, 0.02, 3.0),
    'foundry_demo': (HF, {'HF_DEMO': '1', 'HF_SEED': '1234', 'HF_MUTE': '1'}, 150, 0.03, 4.0),
    'foundry_water': (HF, {'HF_WATER': '1', 'HF_SEED': '1234', 'HF_MUTE': '1'}, 60, 0.04, 4.0),
    'foundry_walk': (HF, {'HF_WALK': '1', 'HF_SEED': '1234', 'HF_MUTE': '1'}, 90, 0.04, 4.0),
    'foundry_pad': (HF, {'HF_DEMO': '1', 'HF_SEED': '1234', 'HF_MUTE': '1', 'HF_PAD': '1'}, 150, 0.03, 4.0),
    'foundry_editor': (HF, {'HF_DEMO': '1', 'HF_SEED': '1234', 'HF_MUTE': '1', 'HF_EDITOR': '1'}, 150, 0.03, 4.0),
    'foundry_stage': (HF, {'HF_DEMO': '1', 'HF_SEED': '1234', 'HF_MUTE': '1', 'HF_STAGE': '1'}, 150, 0.03, 4.0),
    'foundry_rules': (HF, {'HF_DEMO': '1', 'HF_SEED': '1234', 'HF_MUTE': '1', 'HF_RULES': '1', 'HF_RULES_SELECT': 'recipes/1/cost/stone'}, 150, 0.03, 4.0),
    'foundry_big_ui': (HF, {'HF_DEMO': '1', 'HF_SEED': '1234', 'HF_MUTE': '1', 'ENGINE_UI_SCALE': '1.5'}, 150, 0.03, 4.0),
}

# name: (project, environment): frame times are read from the engine's own statistics at the end of the run
PERF_CASES = {
    'starter': (MM, {'MARSHMALLOW_STARTER': '1'}),
    'showcase': (MM, {'MARSHMALLOW_SHOWCASE': '1'}),
    'foundry_demo': (HF, {'HF_DEMO': '1', 'HF_SEED': '1234', 'HF_MUTE': '1'}),
}


# ---- pictures ----

def read_png(path):
    """(width, height, rows of RGB bytes) of an 8-bit RGB or RGBA PNG, with the filters undone"""
    d = open(path, 'rb').read()
    pos, idat, w, h, ctype = 8, b'', 0, 0, 2
    while pos < len(d):
        n = struct.unpack('>I', d[pos:pos + 4])[0]
        tag = d[pos + 4:pos + 8]
        if tag == b'IHDR':
            w, h, depth, ctype = struct.unpack('>IIBB', d[pos + 8:pos + 18])
            assert depth == 8 and ctype in (2, 6), 'only 8-bit RGB / RGBA pictures'
        elif tag == b'IDAT':
            idat += d[pos + 8:pos + 8 + n]
        pos += 12 + n
    bpp = 3 if ctype == 2 else 4
    raw = zlib.decompress(idat)
    stride = w * bpp
    rows, prev = [], bytearray(stride)
    at = 0
    for _ in range(h):
        f = raw[at]
        line = bytearray(raw[at + 1:at + 1 + stride])
        at += 1 + stride
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 255
        prev = line
        rows.append(bytes(line[i] for i in range(stride) if bpp == 3 or i % 4 != 3))
    return w, h, rows


def write_png(path, w, h, rows):
    raw = b''.join(b'\x00' + r for r in rows)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def compare(a, b, step=24):
    """(share of pixels differing by more than `step` in some colour, mean absolute difference, a picture of the differences)"""
    (w, h, ra), (w2, h2, rb) = a, b
    assert (w, h) == (w2, h2), 'the pictures are different sizes: %dx%d and %dx%d' % (w, h, w2, h2)
    differing, total_diff, diff_rows = 0, 0, []
    for ya, yb in zip(ra, rb):
        out = bytearray()
        for x in range(w):
            i = x * 3
            d = max(abs(ya[i] - yb[i]), abs(ya[i + 1] - yb[i + 1]), abs(ya[i + 2] - yb[i + 2]))
            total_diff += abs(ya[i] - yb[i]) + abs(ya[i + 1] - yb[i + 1]) + abs(ya[i + 2] - yb[i + 2])
            if d > step:
                differing += 1
                out += bytes((255, 0, 0))
            else:
                out += bytes((ya[i] // 3, ya[i + 1] // 3, ya[i + 2] // 3))
        diff_rows.append(bytes(out))
    return differing / (w * h), total_diff / (w * h * 3), diff_rows


# ---- running games ----

def run_game(project, env, extra_env, timeout=240):
    # every run gets a fresh, empty folder for save files and controls: a test never reads or changes a real save, and does not depend on what an earlier run left
    saves = tempfile.mkdtemp(prefix='engine_test_saves_')
    e = dict(os.environ)
    e.update({'ENGINE_MUTE': '1', 'ENGINE_AUTOCLOSE': '14', 'MARSHMALLOW_SAVES': saves, 'HF_SAVES': saves})
    e.update(env)
    e.update(extra_env)
    t0 = time.time()
    try:
        r = subprocess.run([gradle(project), 'run', '-q'], cwd=project, env=e, capture_output=True, text=True, timeout=timeout, shell=(os.name == 'nt'))
    finally:
        shutil.rmtree(saves, ignore_errors=True)
    return r, time.time() - t0


def unit_tests():
    print('== unit tests')
    e = dict(os.environ)
    e['MARSHMALLOW_TESTS'] = '1'
    r = subprocess.run([gradle(MM), 'run', '-q'], cwd=MM, env=e, capture_output=True, text=True, timeout=600, shell=(os.name == 'nt'))
    lines = [l for l in r.stdout.splitlines() if l.startswith('FAIL') or l.startswith('TESTS') or l.startswith('tests:')]
    for l in lines:
        print('  ' + l)
    summary = [l for l in lines if l.startswith('TESTS')]
    ok = bool(summary) and ' 0 failed' in summary[-1]
    if not summary:
        print('  the tests did not finish:\n' + (r.stdout + r.stderr)[-1500:])
    print('  ' + ('passed' if ok else 'FAILED'))
    return ok


def golden_tests(names, update):
    os.makedirs(GOLDEN, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    print('== golden pictures' + (' (updating)' if update else ''))
    all_ok = True
    for name, (project, env, frame, share_ok, mean_ok) in GOLDEN_CASES.items():
        if names and name not in names:
            continue
        out = os.path.join(OUT, name + '.png')
        if os.path.exists(out):
            os.remove(out)
        r, secs = run_game(project, env, {'ENGINE_SNAPSHOT': out, 'ENGINE_SNAPSHOT_FRAME': str(frame)})
        if not os.path.exists(out):
            print('  %-14s FAILED: no picture was written (%s)' % (name, ((r.stdout + r.stderr).strip().splitlines() or ['no output'])[-1][:100]))
            all_ok = False
            continue
        golden = os.path.join(GOLDEN, name + '.png')
        if update:
            open(golden, 'wb').write(open(out, 'rb').read())
            print('  %-14s updated' % name)
            continue
        if not os.path.exists(golden):
            print('  %-14s FAILED: no golden picture yet (python tests/run.py golden --update)' % name)
            all_ok = False
            continue
        try:
            share, mean, diff = compare(read_png(golden), read_png(out))
        except AssertionError as err:
            print('  %-14s FAILED: %s' % (name, err))
            all_ok = False
            continue
        ok = share <= share_ok and mean <= mean_ok
        print('  %-14s %s  %.2f%% of pixels differ (allowed %.1f%%), mean difference %.2f (allowed %.1f)  [%.0fs]' % (name, 'ok    ' if ok else 'FAILED', share * 100, share_ok * 100, mean, mean_ok, secs))
        if not ok:
            all_ok = False
            w, h, _ = read_png(out)
            write_png(os.path.join(OUT, name + '_diff.png'), w, h, diff)
            print('                 see tests/out/%s.png and tests/out/%s_diff.png' % (name, name))
    return all_ok


def perf_tests(update, slack=1.5):
    print('== frame times (vsync off, average over a few seconds)' + (' (updating)' if update else ''))
    base = json.load(open(BASELINE)) if os.path.exists(BASELINE) else {}
    result, all_ok = {}, True
    for name, (project, env) in PERF_CASES.items():
        r, secs = run_game(project, env, {'ENGINE_VSYNC': '0', 'ENGINE_STATS': '1', 'ENGINE_AUTOCLOSE': '9', 'MARSHMALLOW_VSYNC': '0'})
        ms = None
        for l in (r.stdout + r.stderr).splitlines():
            if 'ms (' in l and 'fps' in l:
                try:
                    ms = float(l.split('ms (')[0].split()[-1])
                except ValueError:
                    pass
        if ms is None:
            print('  %-14s FAILED: no frame time in the output' % name)
            all_ok = False
            continue
        result[name] = ms
        if update or name not in base:
            print('  %-14s %.1f ms' % (name, ms))
            continue
        ok = ms <= base[name] * slack
        print('  %-14s %s  %.1f ms (baseline %.1f, allowed up to %.1f)' % (name, 'ok    ' if ok else 'FAILED', ms, base[name], base[name] * slack))
        all_ok = all_ok and ok
    if update or not base:
        json.dump({**base, **result}, open(BASELINE, 'w'), indent=1)
        print('  baseline written to tests/perf_baseline.json')
    return all_ok


def package_tests():
    """the packaged game: made by one command, runs from a copy anywhere with its own Java, shows its version, and a crash leaves crash.log and an error code"""
    print('== packaging')
    ok = True
    version = '9.9.9-test'
    r = subprocess.run([gradle(HF), 'packageGame', '-q', '-PgameVersion=' + version], cwd=HF, capture_output=True, text=True, timeout=900, shell=(os.name == 'nt'))
    folder = os.path.join(HF, 'build', 'package', 'HarmonicFoundry-' + version)
    built = r.returncode == 0 and os.path.isdir(folder)
    print('  %-40s %s' % ('packageGame makes the folder', 'ok' if built else 'FAILED: ' + (r.stdout + r.stderr)[-300:]))
    if not built:
        return False
    work = tempfile.mkdtemp(prefix='engine_test_package_')
    try:
        game = os.path.join(work, 'game')
        shutil.copytree(folder, game)
        launcher = os.path.join(game, 'HarmonicFoundry.bat' if os.name == 'nt' else 'HarmonicFoundry.sh')
        parts = [('launcher', launcher), ('lib', os.path.join(game, 'lib')), ('assets', os.path.join(game, 'assets', 'blocks.png')),
                 ('runtime', os.path.join(game, 'jre')), ('version', os.path.join(game, 'version.txt'))]
        for name, path in parts:
            good = os.path.exists(path)
            print('  %-40s %s' % ('the folder has its ' + name, 'ok' if good else 'FAILED'))
            ok = ok and good
        version_text = open(os.path.join(game, 'version.txt')).read()
        good = ('version=' + version) in version_text and 'commit=' in version_text and 'built=' in version_text
        print('  %-40s %s' % ('version.txt says version, commit, time', 'ok' if good else 'FAILED: ' + version_text))
        ok = ok and good
        env = dict(os.environ)
        env.update({'GAME_NO_PAUSE': '1', 'ENGINE_AUTOCLOSE': '8', 'ENGINE_MUTE': '1', 'HF_MUTE': '1', 'HF_SEED': '77'})
        for k in ('HF_SAVES', 'ENGINE_SNAPSHOT', 'HF_DEMO'):
            env.pop(k, None)
        # from another folder, as a player's shortcut would
        cmd = [launcher] if os.name != 'nt' else ['cmd', '/c', launcher]
        r1 = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=240)
        good = r1.returncode == 0 and 'world: seed 77' in r1.stdout and 'instruments:' in r1.stdout
        print('  %-40s %s' % ('the packaged game runs and loads its assets', 'ok' if good else 'FAILED: code %d %s' % (r1.returncode, (r1.stdout + r1.stderr)[-300:])))
        ok = ok and good
        good = not os.path.exists(os.path.join(game, 'crash.log'))
        print('  %-40s %s' % ('a normal run leaves no crash.log', 'ok' if good else 'FAILED'))
        ok = ok and good
        env['HF_CRASH_TEST'] = 'boom'
        r2 = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=240)
        log_path = os.path.join(game, 'crash.log')
        log = open(log_path).read() if os.path.exists(log_path) else ''
        good = r2.returncode != 0 and 'NumberFormatException' in log and ('version ' + version) in log and 'Harmonic Foundry stopped with an error' in log
        print('  %-40s %s' % ('a crash gives an error code and crash.log', 'ok' if good else 'FAILED: code %d, log %d chars: %s' % (r2.returncode, len(log), (r2.stdout + r2.stderr)[-300:])))
        ok = ok and good
        good = 'crash.log' in (r2.stdout + r2.stderr)
        print('  %-40s %s' % ('and the launcher says where the log is', 'ok' if good else 'FAILED'))
        ok = ok and good
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return ok


def exe_tests():
    """the Windows program: one command makes it, it runs from any folder, finds its assets, keeps its saves in its own folder, and a crash leaves crash.log"""
    print('== windows program')
    import zipfile
    ok = True
    version = '9.9.9-test'
    r = subprocess.run([gradle(HF), 'distExe', '-q', '-PgameVersion=' + version], cwd=HF, capture_output=True, text=True, timeout=900, shell=(os.name == 'nt'))
    zip_path = os.path.join(HF, 'build', 'package', 'HarmonicFoundry-' + version + '-windows.zip')
    built = r.returncode == 0 and os.path.isfile(zip_path)
    print('  %-40s %s' % ('distExe makes the zip', 'ok' if built else 'FAILED: ' + (r.stdout + r.stderr)[-300:]))
    if not built:
        return False
    work = tempfile.mkdtemp(prefix='engine_test_exe_')
    try:
        zipfile.ZipFile(zip_path).extractall(os.path.join(work, 'unzipped'))
        game = os.path.join(work, 'unzipped', 'Harmonic Foundry')
        exe = os.path.join(game, 'Harmonic Foundry.exe')
        good = os.path.isfile(exe) and os.path.isdir(os.path.join(game, 'runtime')) and os.path.isfile(os.path.join(game, 'app', 'assets', 'blocks.png')) and os.path.isfile(os.path.join(game, 'README.txt'))
        print('  %-40s %s' % ('the zip has the program, runtime, assets', 'ok' if good else 'FAILED'))
        ok = ok and good
        elsewhere = os.path.join(work, 'elsewhere')
        os.makedirs(elsewhere)
        env = dict(os.environ)
        env.update({'GAME_NO_DIALOG': '1', 'ENGINE_AUTOCLOSE': '10', 'ENGINE_MUTE': '1', 'HF_MUTE': '1', 'HF_SEED': '77', 'HF_DEMO': '1', 'ENGINE_CONSOLE': 'save'})
        for k in ('HF_SAVES', 'ENGINE_SNAPSHOT'):
            env.pop(k, None)
        r1 = subprocess.run([exe], cwd=elsewhere, env=env, capture_output=True, text=True, timeout=240)
        saved = os.path.isfile(os.path.join(game, 'app', 'saves', 'foundry_77.json'))
        good = r1.returncode == 0 and saved and not os.listdir(elsewhere)
        print('  %-40s %s' % ('it runs from any folder, saves in its own', 'ok' if good else 'FAILED: code %d saved=%s elsewhere=%s %s' % (r1.returncode, saved, os.listdir(elsewhere), (r1.stdout + r1.stderr)[-200:])))
        ok = ok and good
        env2 = dict(env)
        env2.pop('ENGINE_CONSOLE', None)
        env2['HF_CRASH_TEST'] = 'boom'
        r2 = subprocess.run([exe], cwd=elsewhere, env=env2, capture_output=True, text=True, timeout=240)
        log_path = os.path.join(game, 'app', 'crash.log')
        log = open(log_path).read() if os.path.exists(log_path) else ''
        good = r2.returncode != 0 and 'NumberFormatException' in log and ('version ' + version) in log
        print('  %-40s %s' % ('a crash gives an error code and crash.log', 'ok' if good else 'FAILED: code %d log %d chars' % (r2.returncode, len(log))))
        ok = ok and good
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return ok


def tool_tests():
    """the profiler writes a csv with a header, the frame numbers and a column for each timed section"""
    print('== developer tools')
    out = os.path.join(tempfile.mkdtemp(prefix='engine_test_profile_'), 'profile.csv')
    r, secs = run_game(MM, {'MARSHMALLOW_SHOWCASE': '1'}, {'ENGINE_PROFILE': out, 'ENGINE_AUTOCLOSE': '6'})
    ok = True
    try:
        lines = open(out).read().splitlines()
    except OSError:
        print('  profile  FAILED: no file was written')
        return False
    header = lines[0].split(',')
    rows = [l.split(',') for l in lines[1:]]
    checks = [
        ('header starts with frame and period', header[:2] == ['frame', 'period_ms']),
        ('has a column for each timed section', all(n in header for n in ('simulate', 'world', 'particles'))),
        ('has more than 30 frames', len(rows) > 30),
        ('frames count up', [int(r[0]) for r in rows[:5]] == sorted(int(r[0]) for r in rows[:5])),
        ('periods are numbers above zero', all(float(r[1]) > 0 for r in rows[5:])),
    ]
    for name, good in checks:
        print('  %-40s %s' % (name, 'ok' if good else 'FAILED'))
        ok = ok and good
    shutil.rmtree(os.path.dirname(out), ignore_errors=True)
    # Foundry's hotbar rearranging (the functions behind dragging items between places)
    r2, secs2 = run_game(HF, {'HF_SELFTEST': '1'}, {})
    good = 'hotbar selftest: ok' in r2.stdout
    print('  %-40s %s' % ('foundry hotbar functions', 'ok' if good else 'FAILED: ' + r2.stdout[-300:]))
    ok = ok and good
    # a save written by one run is loaded by the next: the loaded machines play (kinds the demo has; belts and counters carry on from where they were saved)
    saves = tempfile.mkdtemp(prefix='engine_test_saves_')
    try:
        base = {'HF_SEED': '1234', 'HF_MUTE': '1', 'HF_LOG': '1', 'HF_SAVES': saves}
        r_a, _ = run_game(HF, dict(base, HF_DEMO='1', ENGINE_CONSOLE='save'), {'HF_SAVES': saves})
        files = [f for f in os.listdir(saves) if f.endswith('.json')]
        text = open(os.path.join(saves, files[0])).read() if files else ''
        all_a = [l.split(' at frame')[0] for l in r_a.stdout.splitlines() if l.startswith('beat ')]
        kinds = lambda ls: set(l.split(' voice')[0].split(' on ')[1] for l in ls)
        r_b, _ = run_game(HF, base, {'HF_SAVES': saves})
        notes_a = [l.split(' at frame')[0] for l in r_a.stdout.splitlines() if l.startswith('beat ')][:12]
        notes_b = [l.split(' at frame')[0] for l in r_b.stdout.splitlines() if l.startswith('beat ')][:12]
        good = '"stage"' in text and '"version":3' in text.replace(' ', '').split('\n')[0] and len(notes_a) >= 8 and len(notes_b) >= 8 and kinds(notes_b) <= kinds(all_a)
        print('  %-40s %s' % ('foundry save and load (stage)', 'ok' if good else 'FAILED: header=%s, %d vs %d notes, first %r / %r' % (text.split('\n')[0][:90], len(notes_a), len(notes_b), notes_a[:2], notes_b[:2])))
        ok = ok and good
    finally:
        shutil.rmtree(saves, ignore_errors=True)
    good = 'rules selftest: ok' in r2.stdout
    print('  %-40s %s' % ('foundry rules from content.json', 'ok' if good else 'FAILED: ' + r2.stdout[-400:]))
    ok = ok and good
    # the rules file is read again while the game runs: a good change is taken, a file with a mistake is refused with where it is, and the next good one is taken
    rules_dir = tempfile.mkdtemp(prefix='engine_test_rules_')
    try:
        rules_file = os.path.join(rules_dir, 'content.json')
        original = open(os.path.join(HF, 'assets', 'content.json')).read()
        open(rules_file, 'w').write(original)
        e = dict(os.environ)
        e.update({'ENGINE_MUTE': '1', 'HF_MUTE': '1', 'ENGINE_AUTOCLOSE': '30', 'HF_SEED': '1234', 'HF_CONTENT': rules_file, 'HF_SAVES': rules_dir})
        proc = subprocess.Popen([gradle(HF), 'run', '-q'], cwd=HF, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, shell=(os.name == 'nt'))
        time.sleep(13)
        open(rules_file, 'w').write(original.replace('First sound', 'A new first sound').replace('"decay": 1.6', '"decay": 1.2'))
        time.sleep(4)
        open(rules_file, 'w').write(original.replace('"stat": "hits"', '"stat": "hitz"'))
        time.sleep(4)
        open(rules_file, 'w').write(original.replace('First sound', 'Another title'))
        out, _ = proc.communicate(timeout=120)
        good = out.count('rules: read again') >= 2 and out.count('rules: instruments made again') == 2 and 'rules: 1 problems: missions[0].stat: ' in out and "did you mean 'hits'" in out
        print('  %-40s %s' % ('rules are read again while the game runs', 'ok' if good else 'FAILED: ' + '|'.join(l for l in out.splitlines() if l.startswith('rules'))[:300]))
        ok = ok and good
    finally:
        shutil.rmtree(rules_dir, ignore_errors=True)
    # the rules editor in the game: a good change is written to the file in its tidy form and used, a bad one is refused and the file keeps the last good rules
    edit_dir = tempfile.mkdtemp(prefix='engine_test_rules_edit_')
    try:
        edit_file = os.path.join(edit_dir, 'content.json')
        original = open(os.path.join(HF, 'assets', 'content.json')).read()
        open(edit_file, 'w').write(original)
        e = dict(os.environ)
        e.update({'ENGINE_MUTE': '1', 'HF_MUTE': '1', 'ENGINE_AUTOCLOSE': '14', 'HF_SEED': '1234', 'HF_CONTENT': edit_file, 'HF_SAVES': edit_dir, 'HF_RULES': '1',
                  'HF_RULES_SET': 'recipes/0/count=6', 'HF_RULES_SET2': 'missions/0/need=0'})
        r = subprocess.run([gradle(HF), 'run', '-q'], cwd=HF, env=e, capture_output=True, text=True, timeout=240, shell=(os.name == 'nt'))
        written = open(edit_file).read()
        import json as json_module
        try:
            doc = json_module.loads(written)
        except ValueError:
            doc = None
        good = ('rules: saved' in r.stdout and 'rules editor: not saved' in r.stdout and 'missions[0].need: must be at least 1' in r.stdout
                and doc is not None and doc['recipes'][0]['count'] == 6 and doc['missions'][0]['need'] == 1
                and '{ "makes": "belt", "count": 6, "cost": { "stone": 2 } }' in written and '"strings"' in written and len(doc['strings']) > 70)
        print('  %-40s %s' % ('the rules editor writes good changes only', 'ok' if good else 'FAILED: ' + '|'.join(l for l in r.stdout.splitlines() if l.startswith('rules'))[:300]))
        ok = ok and good
    finally:
        shutil.rmtree(edit_dir, ignore_errors=True)
    good = 'machines selftest: ok' in r2.stdout
    print('  %-40s %s' % ('foundry machines on the stage', 'ok' if good else 'FAILED: ' + r2.stdout[-300:]))
    ok = ok and good
    return ok


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    update = '--update' in sys.argv
    what = args[0] if args else 'all'
    names = args[1:]
    ok = True
    if what in ('all', 'unit'):
        ok = unit_tests() and ok
    if what in ('all', 'golden'):
        ok = golden_tests(names, update) and ok
    if what in ('all', 'tools'):
        ok = tool_tests() and ok
    if what in ('all', 'package'):
        ok = package_tests() and ok
    if what in ('all', 'package') and os.name == 'nt':
        ok = exe_tests() and ok
    if what == 'perf':
        ok = perf_tests(update) and ok
    print('\nALL PASSED' if ok else '\nSOME FAILED')
    sys.exit(0 if ok else 1)


main()
