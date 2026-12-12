# UnlimitedBD HA Controller

Created and owned by Shoukhin.

Maintain a persistent, fail-closed local high-availability recommendation state with monotonic health snapshots, standby qualification and explicit fencing evidence.

## Quick start

Python 3.10 or newer; standard library only. Use a dedicated trusted local workspace. No installation into a live service is required.

Use a new local database path. The synthetic example demonstrates the persisted workflow.

```sh
python tool.py example.json --db state.sqlite
```

## Tests

```sh
python -m unittest -v
```

## AI and automation integration

Input: A local SQLite state path, ordered priority roster, complete timestamped health observations, consecutive qualification threshold and explicit fencing evidence per previous owner.

Output: Current recommended owner, monotonically increasing recommendation epoch and blocked or transition reason.

Limitations: Recommendation state only, no real fencing, quorum, route changes, process takeover or execution authority. Fencing evidence is supplied by the operator and not independently verified. Single local store; never use as a distributed lock.

Use only authorized data and systems. Do not publish local inventories, credentials or configuration. This is a scoped v0.1 community implementation, not a certification of the original private deployment.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#HighAvailability #Failover #StateMachine #Sqlite #Reliability #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.
