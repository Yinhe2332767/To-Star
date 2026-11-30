import sys, time, os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import qInstallMessageHandler, QEventLoop, QTimer
from BackgroundGroup.Background import *
from Basics.Config import (
    load_config, get_window_title_override, resolve_save_path,
    relative_save_path, save_config,
)
from Basics.Language import setLang, getLangVar
from Basics import Log
from StarGroup.Star import Star
import Basics.SysIO as SysIO

atls = None


def _install_qt_log_filter():
    """Drop one harmless, platform-dependent QFont polish warning.

    Set TOSTAR_KEEP_QT_WARNINGS=1 to see the original Qt message again.
    """
    def handler(mode, context, message):
        if (
            os.environ.get('TOSTAR_KEEP_QT_WARNINGS') != '1'
            and 'QFont::setPointSize: Point size <= 0 (-1)' in message
        ):
            return
        sys.stderr.write(message + '\n')
        sys.stderr.flush()

    qInstallMessageHandler(handler)

def init_atls():
    global atls
    atls = {
        'star_base' : QPixmap("assets/textures/star_base.png"),
        'star_lit' : QPixmap("assets/textures/star_lit.png"),
        'star_selected' : QPixmap("assets/textures/star_selected.png"),
        'star_lit_anim' : "assets/animations/star_lit.png",
        'star_dim_anim' : "assets/animations/star_dim.png",
        'star_toggle' : "assets/animations/star_toggle.gif" # Appearantly it can't be cached
    }

def starter(): 
    _install_qt_log_filter()
    if getattr(sys, 'frozen', False):
        # Keep assets/lang/save paths relative to the installed folder even
        # when the shortcut has a different working directory.
        os.chdir(os.path.dirname(os.path.abspath(sys.executable)))
    app = QApplication(sys.argv)
    app.setStyleSheet(
        "QToolTip { background-color: #2B2B2B; color: #D8D8D8;"
        " border: 1px solid #4A4A4A; padding: 4px 6px; }"
    )
    config = load_config()
    Log.install_exception_hook()
    Log.log_settings(config, 'startup')
    save_absolute = resolve_save_path(
        config.get('save_path', SysIO.DEFAULT_SAVE_PATH)
    )
    save_relative = relative_save_path(save_absolute)
    SysIO.set_save_path(save_absolute)
    if config.get('save_path') != save_relative:
        config['save_path'] = save_relative
        try:
            save_config(config)
        except OSError:
            pass
    lang = setLang(config.get('language', 'en_us'))
    from Basics.Config import (
        get_startup_curtain_opacity, get_startup_black_fade_ms,
        get_startup_logo_star_delay_ms, get_startup_logo_star_fade_ms,
        get_startup_logo_title_delay_ms, get_startup_logo_title_fade_ms,
        get_startup_switch_delay_ms, get_startup_stars_fade_ms,
    )
    curtain = None
    if config.get('startup_curtain_enabled', True):
        from SupportiveComps.StartupCurtain import StartupCurtain
        curtain = StartupCurtain(
            final_opacity=get_startup_curtain_opacity(),
            black_fade_ms=get_startup_black_fade_ms(),
            star_delay_ms=get_startup_logo_star_delay_ms(),
            star_fade_ms=get_startup_logo_star_fade_ms(),
            title_delay_ms=get_startup_logo_title_delay_ms(),
            title_fade_ms=get_startup_logo_title_fade_ms(),
        )
        curtain.showFullScreen()
        app.processEvents()
        black_loop = QEventLoop()
        curtain.black_done.connect(black_loop.quit)
        curtain.start()
        black_loop.exec()

    recovered_path = SysIO.preserve_recovery()
    data, backup_path = SysIO.read_save(
        keep=int(config.get('max_backup_count', 10))
    )
    init_atls() # Fuck frontend
    window_title = get_window_title_override() or getLangVar('app_title')
    win = Background(atls, title=window_title, lang=lang)
    win.resize(960, 640)
    star_list = populator(
        data, win.scene, atls,
        progress_cb=QApplication.processEvents,
    ) #type:ignore
    if not star_list:
        # A missing/empty save must still produce a visible root instead of a
        # black main screen after the startup curtain.
        fallback_root = Star(0, 0, scene=win.scene, atls=atls, title='root')
        fallback_root.set_lit(True)
        fallback_root.getAutosave().set_lit(True)
        star_list = [fallback_root]
    win.setStarList(star_list)
    win.refreshAllStars()
    app.processEvents()

    if curtain is not None:
        # The main window starts paused on the same splash page.
        win.startSplash()
        app.processEvents()
        # Let the logo reveal finish without cutting it off.
        if not curtain.logo_finished():
            logo_loop = QEventLoop()
            curtain.logo_done.connect(logo_loop.quit)
            logo_total = max(
                get_startup_logo_star_delay_ms() + get_startup_logo_star_fade_ms(),
                get_startup_logo_star_delay_ms()
                + get_startup_logo_title_delay_ms()
                + get_startup_logo_title_fade_ms(),
            )
            QTimer.singleShot(max(15000, logo_total + 2000), logo_loop.quit)
            logo_loop.exec()
        win.setAllStarsOpacity(0.0)
        win.setChromeOpacity(0.0)
        win.showFullScreen()
        win.raise_()
        win.activateWindow()
        app.processEvents()
        win._fitSplashStars()
        # Let the main window paint behind the curtain before removing it.
        if get_startup_switch_delay_ms() > 0:
            switch_loop = QEventLoop()
            QTimer.singleShot(get_startup_switch_delay_ms(), switch_loop.quit)
            switch_loop.exec()
        curtain.finish()
        curtain.close()
        curtain = None
        fade_anim = win.fadeInAllStars(get_startup_stars_fade_ms())
        if fade_anim is not None:
            fade_anim.finished.connect(win.animateAgentDockIn)
        else:
            win.animateAgentDockIn()
    else:
        win.show()
        win.refreshAllStars()
        win.startSplash()
        win.animateAgentDockIn()

    if backup_path is None:
        win.noty.show(getLangVar('backup_failed'), 3)
    if recovered_path:
        win.noty.show(getLangVar('recovery_found') + recovered_path, 5)

    sys.exit(app.exec())

def populator(data, scene, atls, star_list=None, progress_cb=None): 
    """generate Star objects based on data"""
    if star_list is None:
        star_list = []
    if data is None: 
        return []
    for index, dat in enumerate(data): 
        if not isinstance(dat, dict) or isThisAStarDict(dat)<=0: 
            continue
        star_list.append(Star(0,0,scene=scene,atls=atls))
        star_list[-1].setAllFromDict(dat)
        star_list[-1].setTitleShown(True) #TODO left for scale&hide logic
        if progress_cb and index % 20 == 0:
            progress_cb()
    return star_list

if __name__ == "__main__":
    starter()