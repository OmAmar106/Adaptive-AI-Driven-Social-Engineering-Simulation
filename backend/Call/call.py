import subprocess


def call(number: str) -> None:
    subprocess.run(
        [
            "adb",
            "shell",
            "am",
            "start",
            "-a",
            "android.intent.action.CALL",
            "-d",
            f"tel:{number}",
        ],
        check=True,
    )

if __name__=="__main__":
    call("+919702139886")
