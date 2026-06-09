# han-docx-action

[中文](#中文) | [English](#english)

## 中文

`han-docx-action` 在 GitHub Actions 中批量检查中文学术 DOCX 文件。它调用
[han-docx-lint](https://github.com/heavenoracle/han-docx-lint)，支持
[han-docx-rules](https://github.com/heavenoracle/han-docx-rules) 配置，并上传汇总 JSON
报告。

该项目补足中文学术文档的持续集成场景：开放课程资料、实验室文档和论文仓库可以像检查
代码一样检查 DOCX 质量，同时文档只在 GitHub Actions 运行器内处理。

```yaml
name: document-quality

on:
  push:
    paths:
      - "**/*.docx"

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: heavenoracle/han-docx-action@v1
        with:
          paths: documents
          config: rules/coursework.json
```

错误级问题会使检查失败；警告和信息级问题会保留在报告中但不会阻断工作流。

## English

`han-docx-action` checks Chinese academic DOCX files in GitHub Actions. It uses
[han-docx-lint](https://github.com/heavenoracle/han-docx-lint), accepts
[han-docx-rules](https://github.com/heavenoracle/han-docx-rules) profiles, and
uploads an aggregate JSON report.

Documents are processed inside the GitHub Actions runner. Error findings fail
the check; warnings and informational findings remain visible in the report.

## Inputs

| Input | Default | Description |
| --- | --- | --- |
| `paths` | `.` | Newline-separated files, directories, or glob patterns |
| `config` | empty | Path to a version 1 JSON rules profile |
| `lint-ref` | `v0.3.0` | Pinned `han-docx-lint` Git ref to install |
| `fail-on-empty` | `false` | Fail when no DOCX files match `paths` |
| `report` | `han-docx-report.json` | Aggregate JSON report path |

## Outputs

`report`, `files`, `errors`, and `warnings`.

The action writes a GitHub Step Summary and emits annotations for error and
warning findings. Set `lint-ref: main` explicitly only when testing unreleased
checking-engine changes.

## License

MIT
