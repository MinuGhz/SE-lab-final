import run


def test_parser_accepts_scan_loop_interval():
    parser = run.build_parser()
    args = parser.parse_args(["scan", "--service", "all", "--loop", "--interval", "3600"])
    assert args.command == "scan"
    assert args.service == "all"
    assert args.loop is True
    assert args.interval == 3600


def test_rank_command_invokes_management_command(monkeypatch):
    calls = []

    def fake_command(*args):
        calls.append(args)
        return 0

    monkeypatch.setattr(run, "django_command", fake_command)
    assert run.main(["rank", "--service", "ubuntu"]) == 0
    assert calls == [("scan_mirrors", "--service", "ubuntu", "--rank-only")]
