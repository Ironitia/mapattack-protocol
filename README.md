# MARP / MapAttack Response Protocol

Version 0.1.0, experimental. Simulation only. No enforcement or remote shell.
A firewall receives decisions, never vendor commands, table names or credentials.

## Try the preview

Run `python3 check.py` with Python 3 and jsonschema 4.18+ installed to
check the examples and schemas. Pass `--receipts` to validate a stream of
receipts on stdin. These are structural checks, not authorization.
The [Rust agent](https://github.com/Ironitia/mapattack-agent) implements
the local policy. The [pfSense adapter](https://github.com/Ironitia/mapattack-pfsense)
includes an offline demo using all three projects. Additional backends
can interpret the same decisions without changing the wire format.

## Wire format

UTF-8 NDJSON. One decision per LF-terminated line, at most 4096 bytes excluding LF.
No duplicate keys, additional fields, DNS names, prefixes, ports or zone IDs.
Use decision.schema.json with format checking enabled. The agent also applies
semantic checks. All examples use documentation networks and a fixed test clock.

- version: marp/1-preview. Unknown versions fail closed.
- tenant, device: case sensitive, bound to the local configuration.
- seq: strictly increasing per tenant/device within one live session. A valid
  in-scope, timely sequence is consumed even if local policy rejects the IP.
- issued_at: UTC Unix seconds. At most 5 s in the future, at most 30 s old.
- ttl: seconds from issued_at until expiration. Expired messages are rejected.
  A block's simulated lifetime also ends at this instant. An unblock never kills states.
- ip: one IPv4 or IPv6 host. IPv4-mapped IPv6 is canonicalized to IPv4 first.
- kill_states: optional capability requested explicitly by a required flag.
  Local policy can refuse it. A duplicate block never triggers a second state kill.

## Feedback

For each line, return one JSON object with version, tenant, device, seq (null if
unparseable), status and reason. Status is simulated, ignored or rejected, never
applied. Only simulated decisions include action, normalized ip, kill_states and
expires_at. See receipt.schema.json. Neither a receipt nor the preview adapter
confirms any firewall action. An offline preview may use stdin/stdout.
A network session uses outbound TLS 1.3 with mutual authentication; the server
must bind the client certificate to the tenant/device and authorize the stream.
Never send a key, pairing token or password over this protocol.

## Optional lab identity profile

Manual enrollment is out of band. Use one self-signed P-256 client certificate
per device, SHA-256 signature, CA false, digitalSignature, clientAuth only and
one URI SAN `urn:mapattack:TENANT:DEVICE` (case sensitive, same identifiers as
on the wire). Limit validity to 90 days. The operator checks the SHA-256
fingerprint of the DER leaf through an independent trusted channel.
Pin the exact client leaf in the tenant registry. Recheck expiry, revocation
and tenant status at verification time. An uploaded certificate is not proof
of key possession. Validate the server independently. Use a fresh key for
rotation. This does not change the marp/1-preview decision or receipt schema.

## Limits

No persistent cursor, bulk replacement, automatic certificate enrollment, policy server,
or enforcement in this preview. Discard session state on disconnect.
Production needs persistent replay protection, authenticated reconciliation
after gaps/restart, revocation, per-device capabilities and independent local
exceptions. The protocol is separate from the full-list download API.

License: Apache-2.0.
