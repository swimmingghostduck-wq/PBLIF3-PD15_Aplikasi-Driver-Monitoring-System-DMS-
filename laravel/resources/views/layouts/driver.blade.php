<!DOCTYPE html>
<html lang="id" data-radius="soft" data-buttons="solid" data-motion="on">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="page-type" content="software">
    <meta name="site-kind" content="software">
    <meta name="theme-color" content="#eef0f3">
    <title>@yield('title', 'DriveSafe — Driver Monitoring System')</title>
    <link rel="icon" type="image/svg+xml" href="{{ asset('logo.svg') }}">

    <!-- Google Fonts: Poppins (Heading) & Inter (Body) -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@600;700;800&display=swap" rel="stylesheet">

    <!-- Theme & Accent Loader (runs before paint to prevent flash) -->
    <script>
    (function () {
        var KEY = 'dsTheme';
        var VALID_ACCENTS = { blue: 1, emerald: 1, teal: 1, rose: 1, orange: 1 };
        function read() {
            try { return JSON.parse(localStorage.getItem(KEY) || '{}'); }
            catch (e) { return {}; }
        }
        window.dsReadTheme = function () {
            var t = read();
            var accent = VALID_ACCENTS[t.accent] ? t.accent : 'blue';
            return { mode: t.mode || 'light', accent: accent };
        };
        window.dsApplyTheme = function (mode, accent, save) {
            var t = window.dsReadTheme();
            mode = mode || t.mode;
            accent = VALID_ACCENTS[accent] ? accent : t.accent;
            var dark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
            var resolved = mode === 'auto' ? (dark ? 'dark' : 'light') : mode;
            var h = document.documentElement;
            h.setAttribute('data-theme', resolved);
            h.setAttribute('data-accent', accent);
            var metaTheme = document.querySelector('meta[name="theme-color"]');
            if (metaTheme) metaTheme.setAttribute('content', resolved === 'dark' ? '#0b0c0e' : '#eef0f3');
            if (save) {
                try { localStorage.setItem(KEY, JSON.stringify({ mode: mode, accent: accent })); } catch (e) {}
            }
        };
        window.dsApplyTheme();
        if (window.matchMedia) {
            var mq = window.matchMedia('(prefers-color-scheme: dark)');
            var onChange = function () { if (window.dsReadTheme().mode === 'auto') window.dsApplyTheme(); };
            if (mq.addEventListener) mq.addEventListener('change', onChange);
        }
    })();
    </script>

    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: {
                        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
                        heading: ['Poppins', 'Inter', 'ui-sans-serif', 'sans-serif'],
                        mono: ['ui-monospace', 'SFMono-Regular', 'Menlo', 'Monaco', 'monospace']
                    },
                    colors: {
                        primary: '#1f2de6',
                        secondary: '#0f766e',
                        danger: '#dc2626',
                        warning: '#d97706',
                        success: '#059669'
                    }
                }
            }
        }
    </script>

    <style>
        :root {
            /* Dealt Palette: cool-grey-cobalt */
            --p-bg: #eef0f3;
            --p-surface: #e2e5ea;
            --p-card: #ffffff;
            --p-ink: #0b0c0e;
            --p-muted: #5d6470;
            --p-line: rgba(11, 12, 14, 0.12);
            --p-line-subtle: rgba(11, 12, 14, 0.07);
            --p-action: #1f2de6;
            --p-action-hover: #1723bf;
            --p-action-ink: #ffffff;
            --p-action-soft: rgba(31, 45, 230, 0.08);
            --p-action-rgb: 31, 45, 230;

            /* Compatibility aliases for monitor.blade.php */
            --ds-card: var(--p-card);
            --ds-bg2: var(--p-bg);
            --ds-border: var(--p-line);
            --ds-text: var(--p-ink);
            --ds-muted: var(--p-muted);
            --ac-600: var(--p-action);
            --ac-700: var(--p-action-hover);
            --ac-300: #93c5fd;
            --ac-rgb: var(--p-action-rgb);

            /* Radius & Motion Tokens */
            --r-sm: 8px;
            --r-md: 12px;
            --r-lg: 18px;
            --r-btn: 10px;
            --ease: cubic-bezier(.2, .8, .2, 1);
            --ease-enter: cubic-bezier(.22, 1, .36, 1);
        }

        /* Non-violet Accent Overrides */
        html[data-accent="emerald"] { --p-action: #059669; --p-action-hover: #047857; --p-action-soft: rgba(5, 150, 105, 0.09); --p-action-rgb: 5, 150, 105; --ac-300: #6ee7b7; }
        html[data-accent="teal"]    { --p-action: #0f766e; --p-action-hover: #115e59; --p-action-soft: rgba(15, 118, 110, 0.09); --p-action-rgb: 15, 118, 110; --ac-300: #5eead4; }
        html[data-accent="rose"]    { --p-action: #e11d48; --p-action-hover: #be123c; --p-action-soft: rgba(225, 29, 72, 0.09); --p-action-rgb: 225, 29, 72; --ac-300: #fda4af; }
        html[data-accent="orange"]  { --p-action: #ea580c; --p-action-hover: #c2410c; --p-action-soft: rgba(234, 88, 12, 0.09); --p-action-rgb: 234, 88, 12; --ac-300: #fdba74; }

        /* Dark Grade */
        html[data-theme="dark"] {
            color-scheme: dark;
            --p-bg: #0b0c0e;
            --p-surface: #14161a;
            --p-card: #121418;
            --p-ink: #eef0f3;
            --p-muted: #8e94a0;
            --p-line: rgba(238, 240, 243, 0.13);
            --p-line-subtle: rgba(238, 240, 243, 0.07);
            --p-action-soft: rgba(var(--p-action-rgb), 0.16);
        }

        html[data-theme="dark"] body {
            background-color: var(--p-bg);
            color: var(--p-ink);
        }

        html[data-theme="dark"] .bg-white { background-color: var(--p-card) !important; }
        html[data-theme="dark"] .bg-slate-50 { background-color: var(--p-surface) !important; }
        html[data-theme="dark"] .bg-slate-100 { background-color: #1b1e24 !important; }
        html[data-theme="dark"] .bg-slate-200 { background-color: #262a33 !important; }
        html[data-theme="dark"] .hover\:bg-slate-50:hover { background-color: #1b1e24 !important; }
        html[data-theme="dark"] .hover\:bg-slate-100:hover,
        html[data-theme="dark"] .hover\:bg-slate-200:hover { background-color: #242830 !important; }
        html[data-theme="dark"] .text-slate-900,
        html[data-theme="dark"] .text-slate-800 { color: var(--p-ink) !important; }
        html[data-theme="dark"] .text-slate-700 { color: #d5d9e2 !important; }
        html[data-theme="dark"] .text-slate-600 { color: #a7aebc !important; }
        html[data-theme="dark"] .text-slate-500,
        html[data-theme="dark"] .text-slate-400 { color: var(--p-muted) !important; }
        html[data-theme="dark"] .border-slate-100,
        html[data-theme="dark"] .border-slate-200,
        html[data-theme="dark"] .border-slate-300 { border-color: var(--p-line) !important; }
        html[data-theme="dark"] .divide-slate-100 > :not([hidden]) ~ :not([hidden]),
        html[data-theme="dark"] .divide-slate-200 > :not([hidden]) ~ :not([hidden]) { border-color: var(--p-line) !important; }

        html[data-theme="dark"] .bg-amber-50 { background-color: rgba(217, 119, 6, 0.14) !important; }
        html[data-theme="dark"] .text-amber-800,
        html[data-theme="dark"] .text-amber-700,
        html[data-theme="dark"] .text-amber-600 { color: #fcd34d !important; }
        html[data-theme="dark"] .border-amber-200 { border-color: rgba(217, 119, 6, 0.35) !important; }

        html[data-theme="dark"] .bg-red-50,
        html[data-theme="dark"] .hover\:bg-red-50:hover { background-color: rgba(220, 38, 38, 0.15) !important; }
        html[data-theme="dark"] .text-red-700,
        html[data-theme="dark"] .text-red-800 { color: #fca5a5 !important; }
        html[data-theme="dark"] .border-red-200 { border-color: rgba(220, 38, 38, 0.35) !important; }

        html[data-theme="dark"] .bg-emerald-50 { background-color: rgba(5, 150, 105, 0.15) !important; }
        html[data-theme="dark"] .text-emerald-800,
        html[data-theme="dark"] .text-emerald-700 { color: #6ee7b7 !important; }
        html[data-theme="dark"] .border-emerald-200 { border-color: rgba(5, 150, 105, 0.35) !important; }

        html[data-theme="dark"] select,
        html[data-theme="dark"] input:not([type="checkbox"]):not([type="radio"]):not([type="range"]),
        html[data-theme="dark"] textarea {
            background-color: var(--p-surface);
            color: var(--p-ink);
            border-color: var(--p-line);
        }

        /* Base Reset & System Rules */
        * { box-sizing: border-box; }
        html, body { margin: 0; }
        body {
            background-color: var(--p-bg);
            color: var(--p-ink);
            font-family: 'Inter', ui-sans-serif, system-ui, sans-serif;
            -webkit-font-smoothing: antialiased;
        }
        h1, h2, h3, .font-heading {
            font-family: 'Poppins', 'Inter', ui-sans-serif, system-ui, sans-serif;
        }
        .tabular-nums { font-variant-numeric: tabular-nums; }

        /* Skip link: hidden until Tab, overlays left edge cleanly */
        .skip-link {
            position: fixed;
            left: -9999px;
            top: 12px;
            z-index: 100;
            padding: 10px 16px;
            border-radius: var(--r-btn);
            background: var(--p-ink);
            color: var(--p-card);
            font-size: 13px;
            font-weight: 600;
            text-decoration: none;
        }
        .skip-link:focus {
            left: 16px;
            outline: 2px solid var(--p-action);
            outline-offset: 2px;
        }

        /* Focus ring: 2px action colour, 2px offset */
        a:focus-visible,
        button:focus-visible,
        input:focus-visible,
        select:focus-visible,
        textarea:focus-visible {
            outline: 2px solid var(--p-action);
            outline-offset: 2px;
        }

        /* System Buttons: 44px tap target, crisp hover step & press */
        .ds-btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            min-height: 44px;
            padding: 0 20px;
            border-radius: var(--r-btn);
            font-size: 14px;
            font-weight: 600;
            line-height: 1;
            cursor: pointer;
            text-decoration: none;
            transition: background-color 150ms var(--ease), border-color 150ms var(--ease), color 150ms var(--ease), transform 150ms var(--ease);
            white-space: nowrap;
        }
        .ds-btn-sm {
            min-height: 40px;
            padding: 0 14px;
            font-size: 13px;
        }
        .ds-btn-primary {
            background-color: var(--p-action);
            color: var(--p-action-ink);
            border: 1px solid var(--p-action);
        }
        .ds-btn-secondary {
            background-color: var(--p-card);
            color: var(--p-ink);
            border: 1px solid var(--p-line);
        }
        .ds-btn-danger-soft {
            background-color: rgba(220, 38, 38, 0.08);
            color: #dc2626;
            border: 1px solid rgba(220, 38, 38, 0.22);
        }
        html[data-theme="dark"] .ds-btn-danger-soft {
            color: #fca5a5;
            background-color: rgba(220, 38, 38, 0.14);
            border-color: rgba(220, 38, 38, 0.35);
        }
        @media (hover: hover) and (pointer: fine) {
            .ds-btn-primary:hover {
                background-color: var(--p-action-hover);
                border-color: var(--p-action-hover);
                transform: translateY(-1px);
            }
            .ds-btn-secondary:hover {
                background-color: var(--p-surface);
                border-color: var(--p-ink);
                transform: translateY(-1px);
            }
            .ds-btn-danger-soft:hover {
                background-color: rgba(220, 38, 38, 0.14);
                transform: translateY(-1px);
            }
        }
        .ds-btn:active {
            transform: translateY(1px) scale(0.985);
            transition-duration: 90ms;
        }

        /* System Cards: 1px hairline border, flat surface */
        .ds-card {
            background-color: var(--p-card);
            border: 1px solid var(--p-line);
            border-radius: var(--r-lg);
        }

        /* Nav link underline & active bar */
        .ds-nav-link {
            position: relative;
            display: inline-flex;
            align-items: center;
            height: 100%;
            padding: 0 14px;
            font-size: 14px;
            font-weight: 500;
            color: var(--p-muted);
            text-decoration: none;
            transition: color 150ms var(--ease);
        }
        .ds-nav-link:hover { color: var(--p-ink); }
        .ds-nav-link[aria-current="page"] {
            color: var(--p-ink);
            font-weight: 600;
        }
        .ds-nav-link[aria-current="page"]::after {
            content: "";
            position: absolute;
            left: 14px;
            right: 14px;
            bottom: 0;
            height: 2px;
            background-color: var(--p-action);
        }

        /* Hero entrance animation (once on load) */
        @keyframes dsEnterUp {
            from { opacity: 0; transform: translateY(12px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .ds-enter {
            animation: dsEnterUp 520ms var(--ease-enter) both;
        }
        .ds-enter-d1 { animation-delay: 80ms; }
        .ds-enter-d2 { animation-delay: 160ms; }
        @media (prefers-reduced-motion: reduce) {
            .ds-enter, .ds-enter-d1, .ds-enter-d2 { animation: none !important; }
            .ds-btn, .ds-btn:hover, .ds-btn:active { transition: none !important; transform: none !important; }
        }

        /* Alarm Pulse */
        @keyframes pulse-fast {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.86; }
        }
        .alarm-pulsing { animation: pulse-fast 0.65s infinite ease-in-out; }

        /* Scrollbars */
        ::-webkit-scrollbar { width: 6px; height: 6px; }
        ::-webkit-scrollbar-track { background: var(--p-bg); }
        ::-webkit-scrollbar-thumb { background: rgba(100, 116, 139, 0.35); border-radius: 9999px; }
        ::-webkit-scrollbar-thumb:hover { background: rgba(100, 116, 139, 0.55); }
    </style>
</head>
<body class="min-h-screen flex flex-col">

    <!-- Fixed-height Opaque Header with 1px Hairline -->
    <header class="sticky top-0 z-40 border-b" style="background-color: var(--p-card); border-color: var(--p-line);">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-6">
            <a class="skip-link" href="#main-content">Lewati ke konten</a>

            <!-- Brand Mark -->
            <a href="{{ route('driver.monitor') }}" class="flex items-center gap-2.5 no-underline shrink-0" aria-label="DriveSafe — Kamera Monitoring">
                <img src="{{ asset('logo.svg') }}" alt="DriveSafe" class="w-8 h-8 shrink-0">
                <div class="leading-tight">
                    <span class="font-heading font-semibold text-[16px] tracking-tight block" style="color: var(--p-ink);">DriveSafe</span>
                    <span class="text-[11px] font-mono hidden sm:block" style="color: var(--p-muted);">Driver Monitoring</span>
                </div>
            </a>

            @auth
            <!-- Desktop Navigation -->
            <nav class="hidden md:flex items-center gap-1 h-full" aria-label="Navigasi utama">
                @if(Auth::user()->isAdmin())
                    <a href="{{ route('admin.dashboard') }}" class="ds-nav-link" @if(request()->routeIs('admin.dashboard')) aria-current="page" @endif>Dashboard</a>
                    <a href="{{ route('admin.manage_drivers') }}" class="ds-nav-link" @if(request()->routeIs('admin.manage_drivers')) aria-current="page" @endif>Pengemudi</a>
                    <a href="{{ route('admin.manage_models') }}" class="ds-nav-link" @if(request()->routeIs('admin.manage_models')) aria-current="page" @endif>Model AI</a>
                @else
                    <a href="{{ route('driver.monitor') }}" class="ds-nav-link" @if(request()->routeIs('driver.monitor')) aria-current="page" @endif>Kamera</a>
                    <a href="{{ route('driver.dashboard') }}" class="ds-nav-link" @if(request()->routeIs('driver.dashboard')) aria-current="page" @endif>Riwayat</a>
                    <a href="{{ route('driver.profile') }}" class="ds-nav-link" @if(request()->routeIs('driver.profile')) aria-current="page" @endif>Profil</a>
                @endif
            </nav>

            <!-- Desktop Right Action -->
            <div class="hidden md:flex items-center gap-3 shrink-0">
                <span class="text-[13px] font-medium truncate max-w-[180px]" style="color: var(--p-muted);">{{ Auth::user()->full_name }}</span>
                <span class="h-4 w-px" style="background-color: var(--p-line);" aria-hidden="true"></span>
                <form action="{{ route('logout') }}" method="POST" class="inline">
                    @csrf
                    <button type="submit" class="ds-btn ds-btn-secondary ds-btn-sm">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="1.8" aria-hidden="true">
                            <path stroke-linecap="round" stroke-linejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path>
                        </svg>
                        <span>Keluar</span>
                    </button>
                </form>
            </div>

            <!-- Mobile Menu Button (44x44) -->
            <button id="navToggle" type="button" onclick="dsNavOpen()" aria-label="Buka menu" aria-expanded="false"
                    class="md:hidden w-11 h-11 flex items-center justify-center rounded-[10px] border cursor-pointer"
                    style="border-color: var(--p-line); color: var(--p-ink); background-color: var(--p-card);">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2" aria-hidden="true">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 12h16M4 18h16"></path>
                </svg>
            </button>
            @endauth
        </div>
    </header>

    @auth
    <!-- Mobile Full-Height Drawer -->
    <div id="navOverlay" class="hidden fixed inset-0 z-50 bg-black/50 md:hidden" onclick="dsNavClose()"></div>
    <aside id="navPanel" aria-label="Menu navigasi" aria-hidden="true"
           class="fixed top-0 right-0 z-50 h-full w-80 max-w-[88%] flex flex-col md:hidden translate-x-full invisible transition-[transform,visibility] duration-200 border-l"
           style="background-color: var(--p-card); border-color: var(--p-line);">
        <div class="flex items-center justify-between px-5 h-16 border-b" style="border-color: var(--p-line);">
            <span class="font-semibold text-[15px]" style="color: var(--p-ink);">Menu</span>
            <button type="button" onclick="dsNavClose()" aria-label="Tutup menu"
                    class="w-11 h-11 -mr-2 flex items-center justify-center rounded-[10px] text-xl leading-none cursor-pointer"
                    style="color: var(--p-ink);">&times;</button>
        </div>
        <div class="px-5 py-4 border-b" style="border-color: var(--p-line);">
            <div class="text-sm font-semibold" style="color: var(--p-ink);">{{ Auth::user()->full_name }}</div>
            <div class="text-xs font-mono mt-0.5 capitalize" style="color: var(--p-muted);">{{ Auth::user()->role }}</div>
        </div>
        <nav class="flex-1 px-3 py-3 space-y-1" aria-label="Menu mobile">
            @if(Auth::user()->isAdmin())
                <a href="{{ route('admin.dashboard') }}" class="flex items-center min-h-[48px] px-4 rounded-[10px] text-sm font-medium" style="{{ request()->routeIs('admin.dashboard') ? 'background-color: var(--p-action-soft); color: var(--p-action); font-weight: 600;' : 'color: var(--p-ink);' }}">Dashboard</a>
                <a href="{{ route('admin.manage_drivers') }}" class="flex items-center min-h-[48px] px-4 rounded-[10px] text-sm font-medium" style="{{ request()->routeIs('admin.manage_drivers') ? 'background-color: var(--p-action-soft); color: var(--p-action); font-weight: 600;' : 'color: var(--p-ink);' }}">Pengemudi</a>
                <a href="{{ route('admin.manage_models') }}" class="flex items-center min-h-[48px] px-4 rounded-[10px] text-sm font-medium" style="{{ request()->routeIs('admin.manage_models') ? 'background-color: var(--p-action-soft); color: var(--p-action); font-weight: 600;' : 'color: var(--p-ink);' }}">Model AI</a>
            @else
                <a href="{{ route('driver.monitor') }}" class="flex items-center min-h-[48px] px-4 rounded-[10px] text-sm font-medium" style="{{ request()->routeIs('driver.monitor') ? 'background-color: var(--p-action-soft); color: var(--p-action); font-weight: 600;' : 'color: var(--p-ink);' }}">Kamera</a>
                <a href="{{ route('driver.dashboard') }}" class="flex items-center min-h-[48px] px-4 rounded-[10px] text-sm font-medium" style="{{ request()->routeIs('driver.dashboard') ? 'background-color: var(--p-action-soft); color: var(--p-action); font-weight: 600;' : 'color: var(--p-ink);' }}">Riwayat</a>
                <a href="{{ route('driver.profile') }}" class="flex items-center min-h-[48px] px-4 rounded-[10px] text-sm font-medium" style="{{ request()->routeIs('driver.profile') ? 'background-color: var(--p-action-soft); color: var(--p-action); font-weight: 600;' : 'color: var(--p-ink);' }}">Profil</a>
            @endif
        </nav>
        <div class="p-4 border-t" style="border-color: var(--p-line);">
            <form action="{{ route('logout') }}" method="POST">
                @csrf
                <button type="submit" class="ds-btn ds-btn-danger-soft w-full">Keluar dari akun</button>
            </form>
        </div>
    </aside>
    <script>
    (function () {
        var panel = document.getElementById('navPanel');
        if (!panel) return;
        var overlay = document.getElementById('navOverlay');
        var btn = document.getElementById('navToggle');
        function open() {
            panel.classList.remove('translate-x-full', 'invisible');
            overlay.classList.remove('hidden');
            panel.setAttribute('aria-hidden', 'false');
            if (btn) btn.setAttribute('aria-expanded', 'true');
        }
        function close() {
            panel.classList.add('translate-x-full', 'invisible');
            overlay.classList.add('hidden');
            panel.setAttribute('aria-hidden', 'true');
            if (btn) btn.setAttribute('aria-expanded', 'false');
        }
        window.dsNavOpen = open;
        window.dsNavClose = close;
        document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
        window.addEventListener('resize', function () { if (window.innerWidth >= 768) close(); });
    })();
    </script>
    @endauth

    <!-- Flash Messages -->
    @if(session('success') || session('danger') || session('warning'))
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-5 w-full space-y-2">
        @if(session('success'))
            <div class="px-4 py-3 rounded-[12px] border bg-emerald-50 border-emerald-200 text-emerald-800 text-sm font-medium flex items-center justify-between">
                <span>{{ session('success') }}</span>
                <button type="button" onclick="this.parentElement.remove()" aria-label="Tutup pesan" class="w-8 h-8 flex items-center justify-center rounded-lg hover:bg-emerald-100 font-bold ml-3 cursor-pointer">&times;</button>
            </div>
        @endif
        @if(session('danger'))
            <div class="px-4 py-3 rounded-[12px] border bg-red-50 border-red-200 text-red-800 text-sm font-medium flex items-center justify-between">
                <span>{{ session('danger') }}</span>
                <button type="button" onclick="this.parentElement.remove()" aria-label="Tutup pesan" class="w-8 h-8 flex items-center justify-center rounded-lg hover:bg-red-100 font-bold ml-3 cursor-pointer">&times;</button>
            </div>
        @endif
        @if(session('warning'))
            <div class="px-4 py-3 rounded-[12px] border bg-amber-50 border-amber-200 text-amber-800 text-sm font-medium flex items-center justify-between">
                <span>{{ session('warning') }}</span>
                <button type="button" onclick="this.parentElement.remove()" aria-label="Tutup pesan" class="w-8 h-8 flex items-center justify-center rounded-lg hover:bg-amber-100 font-bold ml-3 cursor-pointer">&times;</button>
            </div>
        @endif
    </div>
    @endif

    <!-- Main Content -->
    <main id="main-content" class="flex-grow max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 sm:py-6 w-full">
        @yield('content')
    </main>

    <!-- Footer -->
    <footer class="border-t py-5 mt-auto" style="background-color: var(--p-card); border-color: var(--p-line);">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-2 text-[13px]" style="color: var(--p-muted);">
            <span>&copy; 2026 Tim PBL IF3-PD15 &mdash; Politeknik Negeri Batam</span>
            <span class="font-mono text-[12px]">DriveSafe Driver Monitoring System</span>
        </div>
    </footer>

    @yield('scripts')
</body>
</html>
