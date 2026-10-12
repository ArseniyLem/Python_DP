from lab.main import main


def test_cli_exit(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _prompt="": "0")
    main()
    assert "Работа завершена" in capsys.readouterr().out


def test_cli_invalid_choice_then_exit(monkeypatch, capsys):
    answers = iter(["abc", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(answers))
    main()
    output = capsys.readouterr().out
    assert "Неизвестный пункт меню" in output
