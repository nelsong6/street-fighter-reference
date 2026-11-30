# Forgejo workflows

None: the shared CI (pipeline-templates) runs this repository's checks, the declared check in
`ci/checks.json` among them. This folder stays so Forgejo doesn't run `.github/workflows/`,
which is GitHub's, as its own.
