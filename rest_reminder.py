# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 FelixWeekly
"""Launch the installed edition of Rest Reminder."""

if __name__ == "__main__":
    try:
        from desktop_app import main
    except ModuleNotFoundError as error:
        if error.name != "desktop_app":
            raise
        from reminder_core import run_console as main
    main()
