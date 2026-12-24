import argparse

from .youtube import authorize, upload_video


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="newave-youtube")
    subcommands = parser.add_subparsers(dest="command", required=True)

    authorize_parser = subcommands.add_parser("authorize")
    authorize_parser.add_argument(
        "--account",
        default="@DreamScapeStudioDS2",
        help="YouTube handle expected for the OAuth account",
    )

    upload_parser = subcommands.add_parser("upload")
    upload_parser.add_argument("--video", required=True)
    upload_parser.add_argument("--title", required=True)
    upload_parser.add_argument("--description", default="")
    upload_parser.add_argument(
        "--privacy",
        choices=("private", "unlisted", "public"),
        default="private",
    )
    upload_parser.add_argument("--tags", nargs="*", default=None)
    upload_parser.add_argument("--category-id", default="22")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "authorize":
        print(authorize(args.account))
    else:
        result = upload_video(
            video_path=args.video,
            title=args.title,
            description=args.description,
            privacy=args.privacy,
            tags=args.tags,
            category_id=args.category_id,
            channel_handle="@DreamScapeStudioDS2",
        )
        print(result["id"])


if __name__ == "__main__":
    main()
