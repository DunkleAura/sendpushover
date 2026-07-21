# sendpushover

A small, standalone Python 3 command-line client for sending notifications through the [Pushover API](https://pushover.net/api).

> **Warning:** This is an old personal utility and is not production-ready. In particular, verbose output includes the complete API request and may expose credentials.

## Requirements

- Python 3
- A [Pushover](https://pushover.net/) account
- A Pushover application API token
- A Pushover user or group key

The script uses only the Python standard library, so no additional packages are required.

## Installation

Clone the repository and make the script executable if necessary:

```sh
git clone https://github.com/DunkleAura/sendpushover.git
cd sendpushover
chmod +x sendpushover.py
```

You can then run it directly with `./sendpushover.py` or with `python3 sendpushover.py`.

## Configuration

Credentials can be supplied through environment variables:

```sh
export PUSHOVER_TOKEN="your-application-token"
export PUSHOVER_USER="your-user-or-group-key"
```

Alternatively, create a configuration file with an `[api]` section:

```ini
[api]
token = your-application-token
user = your-user-or-group-key
```

The following configuration files are read in order:

1. `/etc/sendpushoverrc`
2. `./sendpushover.cfg`
3. `~/.sendpushoverrc`

Values in later files override earlier files. Environment variables override all configuration files. Protect files containing credentials, for example with `chmod 600 ~/.sendpushoverrc`.

The user key can also be supplied for an individual invocation with `--user`.

## Usage

Send a basic notification:

```sh
./sendpushover.py --message "Backup completed"
```

Set a title and priority:

```sh
./sendpushover.py \
  --title "Backup server" \
  --message "Backup completed successfully" \
  --priority 1
```

Send to a specific user and device, with a link:

```sh
./sendpushover.py \
  --user "user-or-group-key" \
  --device "phone" \
  --message "A new report is available" \
  --url "https://example.com/report" \
  --url-title "Open report"
```

Unless configured through `PUSHOVER_USER` or a configuration file, `--user` is required. `--message` is always required. The default title is the local `username@hostname`.

### Options

| Option | Description |
| --- | --- |
| `-m`, `--message` | Notification text (required) |
| `-u`, `--user` | Pushover user or group key |
| `-s`, `--title` | Notification title |
| `-p`, `--priority` | Pushover notification priority |
| `--device` | Send only to the named device |
| `--url` | Add a supplementary URL |
| `--url-title` | Set the supplementary URL's display title |
| `--sound` | Override the recipient's default notification sound |
| `-q`, `--quiet` | Suppress normal and error output |
| `-v`, `--verbose` | Print debug information (may expose credentials) |
| `-V`, `--version` | Print the script version |
| `-h`, `--help` | Show command-line help |

See Pushover's documentation for supported [priorities](https://pushover.net/api#priority) and [sounds](https://pushover.net/api#sounds). Emergency priority (`2`) is not fully supported because this script does not provide the required `retry` and `expire` parameters.

## Exit status

The command exits with status `0` after a successful API response and status `1` for validation or API errors.

## License

Licensed under the [MIT License](LICENSE).
