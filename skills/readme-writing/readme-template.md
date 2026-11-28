# README template

Replace every `<…>`; delete sections that do not apply. Headings in sentence case unless the project's style guide says otherwise.

````markdown
# <Project name>

<What it does, for whom, in one or two sentences.>

<Why it is useful: the problem it solves. When not to use it.>

**Status:** <experimental | stable | deprecated> · **Supported versions:** <…>

## Quick start

Prerequisites:
- <tool> <exact or minimum version>
- <tool> <version>

```bash
<clone or install command>
<smallest useful run>
```

Expected output:
```text
<captured output from a clean-machine run on YYYY-MM-DD>
```

## Usage

### <Common task 1, verb + object>
```bash
<command>
```

More tasks: [how-to guides](<docs path>).

## Configuration

| Variable | Purpose | Default | Required | Example |
|---|---|---|---|---|
| `<APP_PORT>` | <…> | `8080` | No | `8080` |
| `<DB_PASSWORD>` | <…> | none | Yes | Set from <secret store>; never commit the value |

## Development

```bash
<build command>
<test command>
<lint command>
```

Layout: `<dir>/` <purpose> · `<dir>/` <purpose>

## Documentation
- [<Docs set>](<path>) · [API reference](<path>) · [Architecture](<path>)

## Contributing
See [contribution guidelines](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md).

## Support and security
- Questions: <channel or forum>
- Bugs and requests: <issue tracker>
- Vulnerabilities: report privately as described in [the security policy](SECURITY.md); do not open a public issue.

## Licence
<Licence name> (`<SPDX identifier>`). See [LICENSE](LICENSE).

## Maintainers
<Owning team or role>
````
