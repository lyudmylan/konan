# A stopped attempt, not a result

The two runs of this folder were meant as the smoke runs of the light default investigation (#156), on
`claude-haiku-5-5`, at commit 426ca45. Each session ended with no journal after its first message.

The harness of version 2.1.337 ignores the allow entries of the settings file in a folder that no person
trusted, and the working copy of a round is such a folder. So the harness asked for approval of the first
command of the allow list, `printenv KONAN_ADAPTER`, and no person was present to give it. Each sidecar
records that command under `permission_denials`.

The files are here as they ran. After this attempt the runner gives the allow entries to each session on
the command line. The valid smoke runs are in `eval/runs/smoke-156-konan-b/`.
