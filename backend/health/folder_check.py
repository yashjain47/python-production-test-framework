from pathlib import Path

from backend.startup.startup_models import CheckResult


class FolderCheck:

    REQUIRED_FOLDERS = [

        "Reports",
        "Reports/CSV",
        "Reports/excel",
        "Logs",
        "Logs/runtime",
        "Logs/test_logs",
    ]

    def run(self):

        try:

            created = []

            for folder in self.REQUIRED_FOLDERS:
                path = Path(folder)

                if not path.exists():
                    path.mkdir(parents=True)
                    created.append(folder)

            if created:

                return CheckResult(
                    name="Folders",
                    status=True,
                    message="Created Missing Folders"
                )

            return CheckResult(
                name="Folders",
                status=True,
                message="All Folders Available"
            )

        except Exception as e:

            return CheckResult(
                name="Folders",
                status=False,
                message=str(e)
            )