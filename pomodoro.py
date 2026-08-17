#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""桌面番茄钟（Pomodoro Timer）

一个基于 Tkinter 的番茄工作法计时器，无需安装额外依赖
（Windows 官方 Python 自带 Tkinter）。

运行：python pomodoro.py
"""
import tkinter as tk
from tkinter import messagebox

# 默认时长（分钟）
DEFAULT_WORK = 25
DEFAULT_SHORT_BREAK = 5
DEFAULT_LONG_BREAK = 15
LONG_BREAK_AFTER = 4  # 每完成 4 个番茄进入一次长休息

# 配色
BG = "#2b2b2b"
FG = "#ffffff"
WORK_COLOR = "#e74c3c"         # 工作：番茄红
SHORT_BREAK_COLOR = "#2ecc71"  # 短休息：绿
LONG_BREAK_COLOR = "#3498db"   # 长休息：蓝
DOT_OFF = "#444444"


class PomodoroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("番茄钟")
        self.root.geometry("400x470")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        self.mode = "work"            # work / short_break / long_break
        self.completed_in_cycle = 0   # 当前轮已完成的工作番茄数（0~3）
        self.total_done = 0           # 累计完成番茄总数
        self.remaining = DEFAULT_WORK * 60
        self.running = False
        self.after_id = None

        self._build_ui()
        self._refresh()

    # ---------- 界面 ----------
    def _build_ui(self):
        # 时长设置
        settings = tk.Frame(self.root, bg=BG)
        settings.pack(pady=10)

        self.work_var = tk.IntVar(value=DEFAULT_WORK)
        self.short_var = tk.IntVar(value=DEFAULT_SHORT_BREAK)
        self.long_var = tk.IntVar(value=DEFAULT_LONG_BREAK)
        self._spin(settings, "工作(分)", self.work_var, 0)
        self._spin(settings, "短休(分)", self.short_var, 1)
        self._spin(settings, "长休(分)", self.long_var, 2)

        # 模式标签
        self.mode_label = tk.Label(self.root, text="", font=("Microsoft YaHei", 16, "bold"),
                                   bg=BG, fg=WORK_COLOR)
        self.mode_label.pack(pady=6)

        # 倒计时
        self.time_label = tk.Label(self.root, text="25:00",
                                   font=("Consolas", 56, "bold"), bg=BG, fg=FG)
        self.time_label.pack(pady=2)

        # 本轮 4 个进度点
        dots = tk.Frame(self.root, bg=BG)
        dots.pack(pady=8)
        self.dots = []
        for _ in range(LONG_BREAK_AFTER):
            dot = tk.Label(dots, text="●", font=("Arial", 16), bg=BG, fg=DOT_OFF)
            dot.pack(side="left", padx=6)
            self.dots.append(dot)

        # 计数
        self.count_label = tk.Label(self.root, text="", font=("Microsoft YaHei", 12),
                                    bg=BG, fg="#bbbbbb")
        self.count_label.pack(pady=6)

        # 按钮
        btns = tk.Frame(self.root, bg=BG)
        btns.pack(pady=14)
        self.start_btn = tk.Button(btns, text="开始", width=9, font=("Microsoft YaHei", 12),
                                   command=self.toggle)
        self.start_btn.grid(row=0, column=0, padx=6)
        tk.Button(btns, text="重置", width=9, font=("Microsoft YaHei", 12),
                  command=self.reset).grid(row=0, column=1, padx=6)
        tk.Button(btns, text="跳过", width=9, font=("Microsoft YaHei", 12),
                  command=self.skip).grid(row=0, column=2, padx=6)

    def _spin(self, parent, text, var, col):
        tk.Label(parent, text=text, bg=BG, fg=FG,
                 font=("Microsoft YaHei", 10)).grid(row=0, column=col * 2, padx=(10, 2))
        tk.Spinbox(parent, from_=1, to=120, textvariable=var, width=4,
                   font=("Microsoft YaHei", 10)).grid(row=0, column=col * 2 + 1, padx=(0, 10))

    # ---------- 逻辑 ----------
    def _minutes(self):
        return {"work": self.work_var.get(),
                "short_break": self.short_var.get(),
                "long_break": self.long_var.get()}[self.mode]

    def _mode_text(self):
        return {"work": "专注工作",
                "short_break": "短休息",
                "long_break": "长休息"}[self.mode]

    def _mode_color(self):
        return {"work": WORK_COLOR,
                "short_break": SHORT_BREAK_COLOR,
                "long_break": LONG_BREAK_COLOR}[self.mode]

    def toggle(self):
        if self.running:
            self.running = False
            self._cancel_tick()
            self.start_btn.config(text="继续")
        else:
            self.running = True
            self.start_btn.config(text="暂停")
            self._tick()

    def reset(self):
        self.running = False
        self._cancel_tick()
        self.remaining = self._minutes() * 60
        self.start_btn.config(text="开始")
        self._refresh()

    def skip(self):
        self._transition(count_work=False)

    def _tick(self):
        if not self.running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            self._refresh()
            self.after_id = self.root.after(1000, self._tick)
        else:
            self._transition(count_work=True)

    def _transition(self, count_work):
        self.running = False
        self._cancel_tick()

        finished_text = self._mode_text()

        if self.mode == "work":
            if count_work:
                self.completed_in_cycle += 1
                self.total_done += 1
            if self.completed_in_cycle >= LONG_BREAK_AFTER:
                self.completed_in_cycle = 0
                self.mode = "long_break"
            else:
                self.mode = "short_break"
        else:
            self.mode = "work"

        self.remaining = self._minutes() * 60
        self.start_btn.config(text="开始")
        self._refresh()
        self._notify(f"{finished_text}结束，接下来：{self._mode_text()}")

    def _cancel_tick(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _notify(self, msg):
        self.root.bell()
        try:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except Exception:
            pass
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.attributes("-topmost", False)
        messagebox.showinfo("番茄钟", msg)

    def _refresh(self):
        m, s = divmod(self.remaining, 60)
        self.time_label.config(text=f"{m:02d}:{s:02d}")
        self.mode_label.config(text=self._mode_text(), fg=self._mode_color())
        self.count_label.config(text=f"已完成番茄：{self.total_done} 个")
        for i, dot in enumerate(self.dots):
            on = self.mode == "work" and i < self.completed_in_cycle
            dot.config(fg=WORK_COLOR if on else DOT_OFF)


def main():
    root = tk.Tk()
    PomodoroApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
