"""Phase-1 demo timeline: manual semantic steps with real-time playback."""
import json
import os

from PySide6.QtCore import Qt, QTimer, QPoint, QPointF, QStringListModel, QEvent
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QAbstractButton, QApplication, QComboBox, QCompleter, QDialog,
    QDialogButtonBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
    QLineEdit, QScrollArea,
    QSpinBox, QToolButton, QVBoxLayout, QWidget,
)

from Basics.Graphics import setMyStyle, myStyleSheet
from Basics.Language import getLangVar
from Basics.Config import (
    get_demo_ms_empty_comment, get_demo_ms_per_char, get_demo_timeline_path,
    load_config, normalize_engine, project_root, save_config,
)
from CustomQidgets.SimpleButton import SimpleButton
from SupportiveComps.SecondCheck import SecondCheckBox

try:
    from Basics import Log
except Exception:
    Log = None


CATEGORIES = (
    ('global', 'demo_cat_global'),
    ('main', 'demo_cat_main'),
    ('info', 'demo_cat_info'),
    ('agent', 'demo_cat_agent'),
)

COMMANDS = (
    ('global', 'comment', 'demo_cmd_comment', ''),
    ('global', 'key', 'demo_cmd_key', 'Ctrl+S'),
    ('global', 'type_text', 'demo_cmd_type_text', 'text'),
    ('global', 'mouse_click', 'demo_cmd_mouse_click', 'x,y'),
    ('main', 'new_star', 'demo_cmd_new_star', ''),
    ('main', 'click_star', 'demo_cmd_click_star', 'title'),
    ('main', 'select_star', 'demo_cmd_select_star', 'title'),
    ('main', 'click_button', 'demo_cmd_click_button', 'button text'),
    ('main', 'search_bar', 'demo_cmd_search_bar', 'title or alias'),
    ('main', 'select_stars', 'demo_cmd_select_stars', 'title1|title2'),
    ('main', 'light_selected', 'demo_cmd_light_selected', ''),
    ('main', 'delete_selected', 'demo_cmd_delete_selected', ''),
    ('main', 'undo', 'demo_cmd_undo', ''),
    ('main', 'redo', 'demo_cmd_redo', ''),
    ('main', 'copy_selected', 'demo_cmd_copy_selected', 'scene x,y (optional)'),
    ('main', 'cut_selected', 'demo_cmd_cut_selected', 'scene x,y (optional)'),
    ('main', 'paste', 'demo_cmd_paste', 'scene x,y (optional)'),
    ('main', 'move_copy_point', 'demo_cmd_move_copy_point', 'scene x,y'),
    ('main', 'splash', 'demo_cmd_splash', ''),
    ('main', 'set_engine', 'demo_cmd_set_engine', 'deepseek'),
    ('main', 'search_alias', 'demo_cmd_search_alias', 'query|target title'),
    ('main', 'context_create', 'demo_cmd_context_create', 'scene x,y'),
    ('main', 'tracking_expand', 'demo_cmd_tracking_expand', ''),
    ('main', 'tracking_click', 'demo_cmd_tracking_click', 'star title'),
    ('main', 'clear_selection', 'demo_cmd_clear_selection', ''),
    ('main', 'stop_tracking', 'demo_cmd_stop_tracking', ''),
    ('main', 'focus_star', 'demo_cmd_focus_star', 'star title (optional)'),
    ('main', 'scroll', 'demo_cmd_scroll', 'positive = down'),
    ('main', 'panel_close', 'demo_cmd_panel_close', ''),
    ('info', 'set_field', 'demo_cmd_set_field', 'title=...;brief=...;category=...;author=...'),
    ('info', 'add_alias', 'demo_cmd_add_alias', 'alias'),
    ('info', 'add_prereq', 'demo_cmd_add_prereq', 'star title'),
    ('info', 'set_lit', 'demo_cmd_set_lit', '1 or 0'),
    ('info', 'scroll_panel', 'demo_cmd_scroll_panel', 'positive = down'),
    ('info', 'focus', 'demo_cmd_focus', 'title/brief/category/author/alias/prereq'),
    ('info', 'to_star', 'demo_cmd_to_star', ''),
    ('info', 'reset_panel', 'demo_cmd_reset_panel', ''),
    ('info', 'search_title', 'demo_cmd_search_title', ''),
    ('info', 'light_to_here', 'demo_cmd_light_to_here', ''),
    ('info', 'extinguish_till', 'demo_cmd_extinguish_till', ''),
    ('info', 'extinguish_after', 'demo_cmd_extinguish_after', ''),
    ('agent', 'agent_open', 'demo_cmd_agent_open', ''),
    ('agent', 'agent_fullscreen', 'demo_cmd_agent_fullscreen', ''),
    ('agent', 'agent_collapse', 'demo_cmd_agent_collapse', ''),
    ('agent', 'agent_input', 'demo_cmd_agent_input', 'text'),
    ('agent', 'agent_send', 'demo_cmd_agent_send', ''),
    ('agent', 'agent_scroll', 'demo_cmd_agent_scroll', 'positive = down'),
)
COMMAND_MAP = {
    key: (label, arg_hint)
    for _category, key, label, arg_hint in COMMANDS
}


def timeline_path():
    path = get_demo_timeline_path()
    if not os.path.isabs(path):
        path = os.path.join(project_root(), path)
    return os.path.abspath(path)


def _remember_timeline_path(path):
    path = os.path.abspath(path)
    try:
        root = os.path.abspath(project_root())
        relative = os.path.relpath(path, root)
        if not relative.startswith('..'):
            path = relative
    except ValueError:
        pass
    config = load_config()
    config['demo_timeline_path'] = path
    save_config(config)


class DemoEventRow(QWidget):
    def __init__(self, dialog, data=None, parent=None):
        super().__init__(parent)
        self.dialog = dialog
        data = data or {}
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(5)

        self.index_label = QLabel('1.', self)
        self.index_label.setFixedWidth(24)
        self.index_label.setStyleSheet('color: #8F8F8F;')

        self.delay = QSpinBox(self)
        self.delay.setRange(0, 600000)
        self.delay.setSuffix(' ms')
        self.delay.setValue(int(data.get('delay_ms', 500)))
        self.delay.setFixedWidth(92)

        self.command = QComboBox(self)
        current_category = None
        for category, key, label_key, _arg in COMMANDS:
            if category != current_category:
                current_category = category
                self.command.addItem(
                    '——' + getLangVar(
                        next(label for cat, label in CATEGORIES if cat == category)
                    ) + '——',
                    '__category__',
                )
                item = self.command.model().item(self.command.count() - 1)
                if item is not None:
                    item.setEnabled(False)
            self.command.addItem(getLangVar(label_key), key)
        cmd = str(data.get('command', 'comment'))
        index = self.command.findData(cmd)
        self.command.setCurrentIndex(index if index >= 0 else 0)
        self.command.setFixedWidth(150)

        self.args = QLineEdit(self)
        self.args.setText(str(data.get('args', '') or ''))
        self.args.setPlaceholderText(
            COMMAND_MAP.get(cmd, ('', ''))[1]
        )
        self._completer_model = QStringListModel(self)
        self.args_completer = QCompleter(self._completer_model, self)
        self.args_completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.args_completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.args_completer.setCompletionMode(
            QCompleter.CompletionMode.PopupCompletion
        )
        self.args.setCompleter(self.args_completer)
        self.args.installEventFilter(self)
        self._refresh_suggestions(cmd)
        self.comment = QLineEdit(self)
        self.comment.setText(str(data.get('comment', '') or ''))
        self.comment.setPlaceholderText(getLangVar('demo_comment_hint'))
        self.comment.setMinimumWidth(150)
        self.comment.textChanged.connect(self._changed)

        up = QToolButton(self)
        up.setText('↑')
        up.setToolTip(getLangVar('demo_move_up'))
        down = QToolButton(self)
        down.setText('↓')
        down.setToolTip(getLangVar('demo_move_down'))
        insert = QToolButton(self)
        insert.setText('+')
        insert.setToolTip(getLangVar('demo_insert_after'))
        remove = QToolButton(self)
        remove.setText('×')
        remove.setToolTip(getLangVar('demo_delete'))
        for button in (up, down, insert, remove):
            button.setFixedSize(24, 24)
            button.setStyleSheet(
                'QToolButton { border: none; color: #D0D0D0; '
                'background: transparent; }'
                'QToolButton:hover { background: #3C3C3C; }'
            )

        layout.addWidget(self.index_label)
        layout.addWidget(self.delay)
        layout.addWidget(self.command)
        layout.addWidget(self.args, 1)
        layout.addWidget(self.comment, 1)
        layout.addWidget(up)
        layout.addWidget(down)
        layout.addWidget(insert)
        layout.addWidget(remove)

        self.delay.valueChanged.connect(self._changed)
        self.command.currentIndexChanged.connect(self._command_changed)
        self.args.textChanged.connect(self._changed)
        up.clicked.connect(lambda: dialog.move_row(self, -1))
        down.clicked.connect(lambda: dialog.move_row(self, 1))
        insert.clicked.connect(lambda: dialog.insert_row_after(self))
        remove.clicked.connect(lambda: dialog.remove_row(self))

    def set_index(self, number):
        self.index_label.setText(f'{number}.')

    def _command_changed(self, _index):
        cmd = self.command.currentData()
        if cmd == '__category__':
            return
        self.args.setPlaceholderText(COMMAND_MAP.get(cmd, ('', ''))[1])
        self._refresh_suggestions(cmd)
        self._changed()

    def _refresh_suggestions(self, command):
        suggestions = self.dialog.suggestions_for(str(command))
        self._completer_model.setStringList(suggestions)
        popup = self.args_completer.popup()
        if popup is not None:
            popup.setStyleSheet(
                'QListView { background: #2B2B2B; color: #D8D8D8; '
                'border: 1px solid #4A4A4A; selection-background-color: #4A4A4A; }'
            )

    def _show_all_suggestions(self):
        if not self.args.hasFocus():
            return
        if self._completer_model.rowCount() == 0:
            return
        self.args_completer.setCompletionPrefix('')
        self.args_completer.complete()

    def _hide_unfocused_suggestions(self):
        if self.args.hasFocus():
            return
        popup = self.args_completer.popup()
        if popup is not None:
            popup.hide()

    def eventFilter(self, obj, event):
        if obj is self.args:
            if event.type() in (
                QEvent.Type.FocusIn, QEvent.Type.MouseButtonPress
            ) and not self.args.text():
                QTimer.singleShot(0, self._show_all_suggestions)
            elif event.type() == QEvent.Type.FocusOut:
                QTimer.singleShot(0, self._hide_unfocused_suggestions)
        return super().eventFilter(obj, event)

    def _changed(self):
        self.dialog.save_timeline()

    def to_data(self):
        return {
            'delay_ms': int(self.delay.value()),
            'command': str(self.command.currentData()),
            'args': self.args.text().strip(),
            'comment': self.comment.text().strip(),
        }


class DemoTimelineDialog(QDialog):
    """Manual timeline: no raw recording, import or export in phase 1."""

    def __init__(self, background, parent=None):
        super().__init__(parent or background)
        self.background = background
        self.rows = []
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._step)
        self._playing = False
        self._hidden_for_playback = False
        self._was_fullscreen = False
        self._copy_anchor = None
        self._index = 0

        self.setWindowTitle(getLangVar('demo_timeline_title'))
        self.setWindowFlags(Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.setModal(False)
        self.resize(760, 620)
        setMyStyle(self)
        source = myStyleSheet()
        self.setStyleSheet(
            self.styleSheet()
            + f"""
            QSpinBox, QComboBox, QLineEdit {{
                background-color: {source.get('BG_INPUT')};
                color: {source.get('TEXT_COLOR')};
                border: none;
                border-radius: 3px;
                padding: 3px 5px;
                font-family: "{source.get('FONT_NAME')}";
                font-size: {source.get('FONT_SIZE')}pt;
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background: {source.get('BTN_OK_HOVER_BG')};
                border: none;
                width: 16px;
            }}
            QSpinBox::up-arrow {{
                image: url(assets/ui/arrow_up.svg);
                width: 8px;
                height: 5px;
            }}
            QSpinBox::down-arrow {{
                image: url(assets/ui/arrow_down.svg);
                width: 8px;
                height: 5px;
            }}
            QComboBox::drop-down {{
                background: {source.get('BTN_OK_HOVER_BG')};
                border: none;
                width: 18px;
            }}
            QComboBox::down-arrow {{
                image: url(assets/ui/chevron_down.svg);
                width: 10px;
                height: 6px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {source.get('BG_MAIN')};
                color: {source.get('TEXT_COLOR')};
                border: 1px solid {source.get('BTN_OK_HOVER_BG')};
                selection-background-color: {source.get('BTN_OK_HOVER_BG')};
                selection-color: #FFFFFF;
                font-family: "{source.get('FONT_NAME')}";
                font-size: {source.get('FONT_SIZE')}pt;
            }}
            """
        )

        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 12, 14, 12)
        outer.setSpacing(8)

        title = QLabel(getLangVar('demo_timeline_title'))
        font = title.font()
        font.setBold(True)
        font.setPointSize(13)
        title.setFont(font)
        outer.addWidget(title)

        hint = QLabel(getLangVar('demo_timeline_hint'))
        hint.setWordWrap(True)
        hint.setStyleSheet('color: #A8A8A8;')
        outer.addWidget(hint)

        warning = QLabel(getLangVar('demo_warning'))
        warning.setWordWrap(True)
        warning.setStyleSheet('color: #E2A03F; font-size: 9pt;')
        outer.addWidget(warning)

        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.body = QWidget()
        self.rows_layout = QVBoxLayout(self.body)
        self.rows_layout.setContentsMargins(0, 0, 0, 0)
        self.rows_layout.setSpacing(4)
        self.rows_layout.addStretch(1)
        self.scroll.setWidget(self.body)
        outer.addWidget(self.scroll, 1)

        controls = QHBoxLayout()
        add_btn = SimpleButton(
            getLangVar('demo_add_step'), self.add_row, None,
            myStyleSheet().get('BTN_OK_BG'),
            myStyleSheet().get('BTN_OK_HOVER_BG'),
            myStyleSheet().get('BTN_OK_PRESSED'),
        )
        self.play_btn = SimpleButton(
            getLangVar('demo_play'), self.toggle_play, None,
            '#2E7D4F', '#38945F', '#256640',
        )
        open_btn = SimpleButton(
            getLangVar('demo_open'), self.open_timeline_file, None,
            myStyleSheet().get('BTN_OK_BG'),
            myStyleSheet().get('BTN_OK_HOVER_BG'),
            myStyleSheet().get('BTN_OK_PRESSED'),
        )
        save_as_btn = SimpleButton(
            getLangVar('demo_save_as'), self.save_timeline_as, None,
            myStyleSheet().get('BTN_OK_BG'),
            myStyleSheet().get('BTN_OK_HOVER_BG'),
            myStyleSheet().get('BTN_OK_PRESSED'),
        )
        self.full_btn = SimpleButton(
            getLangVar('demo_fullscreen'), self.toggle_fullscreen, None,
            myStyleSheet().get('BTN_OK_BG'),
            myStyleSheet().get('BTN_OK_HOVER_BG'),
            myStyleSheet().get('BTN_OK_PRESSED'),
        )
        auto_btn = SimpleButton(
            getLangVar('demo_auto_timing'), self.auto_timing, None,
            myStyleSheet().get('BTN_OK_BG'),
            myStyleSheet().get('BTN_OK_HOVER_BG'),
            myStyleSheet().get('BTN_OK_PRESSED'),
        )
        close_btn = SimpleButton(
            getLangVar('demo_close'), self.close, None,
            myStyleSheet().get('BTN_CANCEL_BG'),
            myStyleSheet().get('BTN_CANCEL_HOVER_BG'),
            myStyleSheet().get('BTN_CANCEL_PRESSED'),
        )
        for button in (
            add_btn, self.play_btn, open_btn, save_as_btn,
            self.full_btn, auto_btn, close_btn,
        ):
            button.setFixedWidth(95)
        auto_btn.setFixedWidth(108)
        controls.addWidget(add_btn)
        controls.addWidget(self.play_btn)
        controls.addWidget(open_btn)
        controls.addWidget(save_as_btn)
        controls.addWidget(self.full_btn)
        controls.addWidget(auto_btn)
        controls.addStretch(1)
        controls.addWidget(close_btn)
        outer.addLayout(controls)

        self.status = QLabel('')
        self.status.setWordWrap(True)
        self.status.setStyleSheet('color: #A8A8A8;')
        outer.addWidget(self.status)

        self.save_shortcut = QShortcut(QKeySequence.StandardKey.Save, self)
        self.save_shortcut.activated.connect(self._ctrl_save)
        self.load_timeline()

    def _ctrl_save(self):
        self.save_timeline()
        self.background.showSavedNoty()

    def auto_timing(self):
        count = len(self.rows)
        if not count:
            return
        per = get_demo_ms_per_char()
        empty = get_demo_ms_empty_comment()

        def apply():
            previous = ''
            for index, row in enumerate(self.rows):
                delay = empty if index == 0 else empty + len(previous) * per
                row.delay.setValue(delay)
                previous = row.comment.text().strip()
            self.save_timeline()
            self.background.noty.show(
                getLangVar('demo_auto_timing_done').format(count=count), 3
            )

        SecondCheckBox(
            getLangVar('demo_auto_timing_confirm').format(
                count=count, per=per, empty=empty
            ),
            self,
            apply,
            full_info=True,
        )

    # ------------------------------------------------------------------ data
    def _clear_rows(self):
        for row in list(self.rows):
            self.rows_layout.removeWidget(row)
            row.setParent(None)
            row.deleteLater()
        self.rows = []

    def load_timeline(self, path=None):
        path = path or timeline_path()
        data = {}
        try:
            if os.path.isfile(path):
                with open(path, encoding='utf-8') as handle:
                    data = json.load(handle)
        except (OSError, ValueError):
            data = {}
        self._clear_rows()
        events = data.get('events', []) if isinstance(data, dict) else []
        for event in events:
            if isinstance(event, dict):
                self._append_row(event, save=False)
        if not self.rows:
            self._append_row({'delay_ms': 800, 'command': 'comment', 'args': ''}, save=False)

    def save_timeline(self, path=None):
        explicit = path is not None
        path = path or timeline_path()
        try:
            os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
            tmp = path + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as handle:
                json.dump(
                    {'version': 1,
                     'events': [row.to_data() for row in self.rows]},
                    handle, ensure_ascii=False, indent=4,
                )
                handle.write('\n')
            os.replace(tmp, path)
            if explicit:
                _remember_timeline_path(path)
        except OSError:
            if Log is not None:
                Log.log_exception('demo timeline save')

    def open_timeline_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, getLangVar('demo_open'), timeline_path(),
            'To Star demo timeline (*.json);;JSON (*.json)',
        )
        if not path:
            return
        self.load_timeline(path)
        _remember_timeline_path(path)
        self.save_timeline(path)

    def save_timeline_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, getLangVar('demo_save_as'), timeline_path(),
            'To Star demo timeline (*.json);;JSON (*.json)',
        )
        if not path:
            return
        if not path.lower().endswith('.json'):
            path += '.json'
        self.save_timeline(path)
        _remember_timeline_path(path)

    def suggestions_for(self, command):
        bg = self.background
        if command in ('click_star', 'select_star', 'add_prereq'):
            return sorted(bg.title2Star.keys())
        if command == 'select_stars':
            return ['|'.join(sorted(bg.title2Star.keys())[:3])]
        if command == 'search_bar':
            return sorted(bg.title2Star.keys())
        if command in ('tracking_click', 'focus_star'):
            return sorted(bg.title2Star.keys())
        if command == 'set_engine':
            return ['deepseek', 'openai', 'anthropic', 'google', 'xai']
        if command == 'set_lit':
            return ['1', '0']
        if command == 'focus':
            return ['title', 'brief', 'category', 'author', 'alias', 'prereq']
        if command == 'set_field':
            return ['title=', 'brief=', 'category=', 'author=']
        if command in ('scroll', 'scroll_panel'):
            return ['-3', '3']
        if command in ('click_button', 'type_text'):
            values = set()
            for button in bg.findChildren(QAbstractButton):
                if button.window() is bg:
                    text = button.text().strip()
                    if text:
                        values.add(text)
            if command == 'type_text':
                values.update(
                    row.args.text().strip() for row in self.rows
                    if row.command.currentData() == 'type_text'
                    and row.args.text().strip()
                )
            return sorted(values)
        if command == 'key':
            return [
                'Ctrl+S', 'Ctrl+Z', 'Ctrl+Y', 'Ctrl+A', 'Ctrl+X',
                'Ctrl+V', 'Escape', 'Delete', 'Return', 'Space',
            ]
        return []

    # ----------------------------------------------------------------- rows
    def reindex_rows(self):
        for index, row in enumerate(self.rows, 1):
            row.set_index(index)

    def _append_row(self, data=None, save=True):
        row = DemoEventRow(self, data, self.body)
        self.rows_layout.insertWidget(self.rows_layout.count() - 1, row)
        self.rows.append(row)
        self.reindex_rows()
        if save:
            self.save_timeline()
        return row

    def insert_row_after(self, row):
        if row not in self.rows:
            return
        index = self.rows.index(row) + 1
        new_row = DemoEventRow(self, None, self.body)
        self.rows_layout.insertWidget(index, new_row)
        self.rows.insert(index, new_row)
        self.reindex_rows()
        self.save_timeline()
        new_row.args.setFocus()

    def add_row(self):
        self._append_row()
        self.rows[-1].args.setFocus()

    def remove_row(self, row):
        if row not in self.rows:
            return
        self.rows.remove(row)
        row.setParent(None)
        row.deleteLater()
        self.reindex_rows()
        self.save_timeline()

    def move_row(self, row, delta):
        if row not in self.rows:
            return
        index = self.rows.index(row)
        target = index + delta
        if target < 0 or target >= len(self.rows):
            return
        self.rows.pop(index)
        self.rows.insert(target, row)
        self.rows_layout.removeWidget(row)
        self.rows_layout.insertWidget(target, row)
        self.reindex_rows()
        self.save_timeline()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self.full_btn.setText(getLangVar('demo_fullscreen'))
        else:
            self.showFullScreen()
            self.full_btn.setText(getLangVar('demo_exit_fullscreen'))

    # -------------------------------------------------------------- playback
    def toggle_play(self):
        if self._playing:
            self.stop_play()
        else:
            self.start_play()

    def start_play(self):
        if not self.rows:
            return
        self._playing = True
        self._index = 0
        self.play_btn.setText(getLangVar('demo_stop'))
        self._was_fullscreen = self.isFullScreen()
        self._hidden_for_playback = True
        self.background.demoActive = True
        self.background.topbar.set_demo_playing(True)
        self.hide()
        self._timer.start(max(0, self.rows[0].delay.value()))

    def stop_play(self, reveal=True):
        self._playing = False
        self._timer.stop()
        self.background.demoActive = False
        self.background.demoCommentActive = False
        self.background.demoCommentText = ''
        self.background.topbar.set_demo_playing(False)
        self.play_btn.setText(getLangVar('demo_play'))
        self.status.setText('')
        if self._hidden_for_playback:
            self._hidden_for_playback = False
            if reveal:
                if self._was_fullscreen:
                    self.showFullScreen()
                    self.full_btn.setText(getLangVar('demo_exit_fullscreen'))
                else:
                    self.show()
                    self.full_btn.setText(getLangVar('demo_fullscreen'))
                self.raise_()
                self.activateWindow()

    def _step(self):
        if not self._playing:
            return
        if self._index >= len(self.rows):
            self.stop_play()
            return
        row = self.rows[self._index]
        command = row.command.currentData()
        args = row.args.text().strip()
        self.status.setText(getLangVar('demo_current').format(
            i=self._index + 1, n=len(self.rows),
            command=row.command.currentText(),
        ))
        comment = row.comment.text().strip()
        self.background.demoCommentActive = bool(comment)
        self.background.demoCommentText = comment
        if comment:
            # The delay on this row is the wait BEFORE this step. The
            # comment must survive the wait before the NEXT step, so use
            # the next row's delay; for the last row fall back to its own.
            if self._index + 1 < len(self.rows):
                wait_ms = self.rows[self._index + 1].delay.value()
            else:
                wait_ms = row.delay.value()
            self.background.noty.show(
                comment, max(3.0, wait_ms / 1000.0)
            )
        else:
            self.background.noty.dismiss()
        try:
            self._execute(command, args)
            self.background.noty.raise_()
        except Exception as exc:
            if Log is not None:
                Log.log_exception('demo playback', exc)
            self.status.setText(str(exc))
        self._index += 1
        if self._index >= len(self.rows):
            self.stop_play()
            return
        self._timer.start(max(1, self.rows[self._index].delay.value()))

    def _auto_confirm_second_check(self):
        for widget in QApplication.topLevelWidgets():
            if not isinstance(widget, SecondCheckBox) or not widget.isVisible():
                continue
            button = widget.buttonBox.button(
                QDialogButtonBox.StandardButton.Ok
            )
            if button is not None:
                button.click()

    def _finish_context_create(self):
        menu = self.background.rc_menu
        for action in menu.actions():
            if action.text() == getLangVar('create_star'):
                action.trigger()
                menu.close()
                return
        menu.close()

    @staticmethod
    def _scene_point(args):
        x_text, _, y_text = args.partition(',')
        return QPointF(float(x_text.strip()), float(y_text.strip()))

    def _set_copy_anchor(self, bg, args):
        if args.strip():
            scene_pos = self._scene_point(args)
        elif self._copy_anchor is not None:
            scene_pos = self._copy_anchor
        else:
            scene_pos = bg.view.mapToScene(bg.view.viewport().rect().center())
        self._copy_anchor = scene_pos
        bg.lastMouse = bg.view.mapFromScene(scene_pos)

    def _execute(self, command, args):
        bg = self.background
        if command == 'comment':
            pass
        elif command == 'search_bar':
            bg.topbar.search_input.setText(args)
            bg.topbar._onReturn()
        elif command == 'select_stars':
            titles = [part.strip() for part in args.split('|') if part.strip()]
            stars = [bg.title2Star[title] for title in titles if title in bg.title2Star]
            if not stars:
                raise RuntimeError('No matching stars: ' + args)
            bg.clearSelection()
            bg.selectedStars = stars
            for star in stars:
                star.setSelected(True)
            bg.refreshTitleVisibility()
        elif command == 'light_selected':
            bg.lightSelected()
        elif command == 'delete_selected':
            QTimer.singleShot(1000, self._auto_confirm_second_check)
            bg.delKey()
        elif command == 'undo':
            bg.ctrlZ()
        elif command == 'redo':
            bg.ctrlY()
        elif command in ('copy_selected', 'cut_selected'):
            self._set_copy_anchor(bg, args)
            if command == 'copy_selected':
                bg.copyStars()
            else:
                bg.cutStars()
        elif command == 'paste':
            if not getattr(bg, 'movingStars', False):
                raise RuntimeError('No copied or cut stars to paste')
            if args.strip():
                point = self._scene_point(args)
                anchor = [point.x(), point.y()]
                if getattr(bg, 'cutting', False):
                    bg.cutPos = anchor
                else:
                    bg.copyPos = anchor
            anchor = bg.cutPos if getattr(bg, 'cutting', False) else bg.copyPos
            pasted = list(bg.copiedStar)
            for index, star in enumerate(bg.copiedStar):
                if index < len(bg.relaPoses):
                    star.move_to(
                        anchor[0] + bg.relaPoses[index][0],
                        anchor[1] + bg.relaPoses[index][1],
                    )
                    star.draw()
            bg.handlePaste()
            if pasted:
                bg.focusStars(pasted, duration=450)
        elif command == 'move_copy_point':
            self._set_copy_anchor(bg, args)
        elif command == 'splash':
            bg.returnToSplash()
        elif command == 'set_engine':
            engine = normalize_engine(args)
            config = load_config()
            config['search_engine'] = engine
            save_config(config)
            bg.agentPanel.set_engine(engine)
        elif command == 'search_alias':
            query, _, target = args.partition('|')
            query = query.strip()
            target = target.strip() or query
            bg.topbar.search_input.setText(query)
            bg.topbar.refreshCandidates()
            QTimer.singleShot(800, lambda: bg.jumpToStar(target))
        elif command == 'context_create':
            if ',' in args:
                x_text, _, y_text = args.partition(',')
                scene_pos = QPointF(float(x_text.strip()), float(y_text.strip()))
            else:
                view = bg.view
                scene_pos = view.mapToScene(view.viewport().rect().center())
            bg.rcScenePos = scene_pos
            view_pos = bg.view.mapFromScene(scene_pos)
            global_pos = bg.view.viewport().mapToGlobal(view_pos)
            bg.rc_menu.popup_at(global_pos.x(), global_pos.y())
            QTimer.singleShot(1000, self._finish_context_create)
        elif command == 'tracking_expand':
            if not bg.trackingPanel.expanded:
                bg.trackingPanel.toggle()
        elif command == 'tracking_click':
            if not bg.trackingPanel.expanded:
                bg.trackingPanel.toggle()
            bg.trackingPanel.navigateRequested.emit(args)
        elif command == 'clear_selection':
            bg.clearSelection()
        elif command == 'stop_tracking':
            bg.stopTracking()
        elif command == 'focus_star':
            title = args.strip()
            star = bg.title2Star.get(title) if title else None
            if star is None:
                star = bg.panel.current_star
            if star is None and bg.selectedStars:
                star = bg.selectedStars[-1]
            if star is None:
                raise RuntimeError('No star to focus')
            bg.focusStars([star], duration=600)
        elif command == 'new_star':
            bg.createStar(panel=True)
        elif command == 'set_field':
            panel = bg.panel
            if not panel.current_star or not panel.getInframe():
                raise RuntimeError('InfoPanel is not open')
            fields = {}
            for part in args.split(';'):
                key, sep, value = part.partition('=')
                if sep:
                    fields[key.strip().lower()] = value.strip()
            if 'title' in fields:
                panel.title_input.setText(fields['title'])
            if 'brief' in fields:
                panel.brief_input.setPlainText(fields['brief'])
            if 'category' in fields:
                panel.category_input.setText(fields['category'])
            if 'author' in fields:
                panel.author_input.setText(fields['author'])
            panel.save_to_star()
        elif command == 'add_alias':
            panel = bg.panel
            if not panel.current_star or not panel.getInframe():
                raise RuntimeError('InfoPanel is not open')
            panel.othernames.addItem(args)
            panel.autosave('othernames', panel.othernames.getItems(), forced=True)
            panel.save_to_star()
        elif command == 'add_prereq':
            panel = bg.panel
            if not panel.current_star or not panel.getInframe():
                raise RuntimeError('InfoPanel is not open')
            panel.addPrereqTitle(args)
            panel.save_to_star()
        elif command == 'set_lit':
            panel = bg.panel
            if not panel.current_star:
                raise RuntimeError('No current star')
            bg.setSingleLit(panel.current_star, args.strip() in ('1', 'true', 'True'))
        elif command == 'scroll':
            bar = bg.view.verticalScrollBar()
            bar.setValue(bar.value() + int(float(args)))
        elif command == 'scroll_panel':
            panel = bg.panel
            if not panel.current_star or not panel.getInframe():
                raise RuntimeError('InfoPanel is not open')
            bar = panel.scrollee.verticalScrollBar()
            bar.setValue(bar.value() + int(float(args)))
        elif command == 'focus':
            panel = bg.panel
            field = args.strip().lower()
            widgets = {
                'title': panel.title_input,
                'brief': panel.brief_input,
                'category': panel.category_input,
                'author': panel.author_input,
                'alias': panel.add_othernames,
                'prereq': panel.add_prereq,
            }
            widget = widgets.get(field)
            if widget is None:
                raise RuntimeError('Unknown field: ' + field)
            widget.setFocus()
        elif command == 'search_title':
            panel = bg.panel
            if not panel.current_star:
                raise RuntimeError('No current star')
            panel.search_current_title()
        elif command in (
            'light_to_here', 'extinguish_till', 'extinguish_after',
            'reset_panel',
        ):
            panel = bg.panel
            if not panel.current_star or not panel.getInframe():
                raise RuntimeError('InfoPanel is not open')
            QTimer.singleShot(1000, self._auto_confirm_second_check)
            if command == 'light_to_here':
                panel._confirm_lighten_to_here()
            elif command == 'extinguish_till':
                panel._confirm_extinguish_till()
            elif command == 'extinguish_after':
                panel._confirm_extinguish_after()
            else:
                panel.reset_with_confirm()
        elif command == 'to_star':
            panel = bg.panel
            if not panel.current_star or not panel.getInframe():
                raise RuntimeError('InfoPanel is not open')
            panel._on_tracking_clicked()
        elif command == 'agent_open':
            if not bg.agentPanel.expanded:
                bg.agentPanel.open_panel()
        elif command == 'agent_fullscreen':
            if not bg.agentPanel.expanded:
                bg.agentPanel.open_panel()
            if not bg.agentPanel.fullscreen:
                bg.agentPanel.toggle_fullscreen()
        elif command == 'agent_collapse':
            bg.agentPanel.close_panel()
        elif command == 'agent_input':
            bg.agentPanel.input.setPlainText(args)
            bg.agentPanel.input.setFocus()
        elif command == 'agent_send':
            bg.agentPanel.send_current()
        elif command == 'agent_scroll':
            bar = bg.agentPanel.chat.verticalScrollBar()
            bar.setValue(bar.value() + int(float(args)))
        elif command == 'click_star':
            bg.jumpToStar(args)
        elif command == 'select_star':
            star = bg.title2Star.get(args)
            if star is None:
                raise RuntimeError('Star not found: ' + args)
            bg.clearSelection()
            bg.selectedStars = [star]
            star.setSelected(True)
            bg.refreshTitleVisibility()
        elif command == 'click_button':
            target = None
            for button in bg.findChildren(QAbstractButton):
                if button.text().strip() == args or button.objectName() == args:
                    target = button
                    break
            if target is None:
                raise RuntimeError('Button not found: ' + args)
            target.click()
        elif command == 'key':
            sequence = QKeySequence(args)
            if sequence.isEmpty():
                raise RuntimeError('Invalid key: ' + args)
            combo = sequence[0]
            QTest.keyClick(bg, combo.key(), combo.keyboardModifiers())
        elif command == 'type_text':
            widget = QApplication.focusWidget() or bg
            QTest.keyClicks(widget, args)
        elif command == 'mouse_click':
            x_text, _, y_text = args.partition(',')
            point = QPoint(int(x_text.strip()), int(y_text.strip()))
            widget = QApplication.widgetAt(point) or bg
            QTest.mouseClick(
                widget, Qt.MouseButton.LeftButton,
                Qt.KeyboardModifier.NoModifier,
                widget.mapFromGlobal(point),
            )
        elif command == 'panel_close':
            if bg.panel.getInframe():
                bg.panelOff()
        else:
            raise RuntimeError('Unknown command: ' + command)

    def closeEvent(self, event):
        self.stop_play(reveal=False)
        self.save_timeline()
        if getattr(self.background, 'demoTimelineDialog', None) is self:
            self.background.demoTimelineDialog = None
        super().closeEvent(event)
