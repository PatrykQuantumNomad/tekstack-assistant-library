import subprocess


def main():
    subprocess.run(["./build_and_publish.sh"], check=True)


if __name__ == "__main__":
    main()
