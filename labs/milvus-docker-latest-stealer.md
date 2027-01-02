# `latest` Was the Vulnerability — Milvus Docker Images (2026-12-22 to 2026-12-31)

**Status: INTEL CARD · Credential-stealing images served
under the `latest` tag for nine days; tags restored
2026-12-31, already-pulled copies unchanged**
**Severity:** confirmed supply-chain compromise;
**no CVE**; not in CISA KEV

> Anti-inflation: reading this card = L1 at most.
> Evidence toward L2 is an image inventory showing no
> affected digest (or a stop + rotation record for any
> host or cluster that ran one).

## The case (disclosed by Milvus 2026-12-31)

- Between 09:08 UTC on 2026-12-22 and 02:52:45 UTC on
  2026-12-31, an unauthorized party pushed malicious
  `linux/amd64` images to `milvusdb` repositories on
  Docker Hub under the `latest` tag (pulling with no tag
  is the same thing). Milvus confirms malicious code in
  `milvusdb/milvus:latest`, `milvusdb/milvus-operator:latest`,
  `milvusdb/milvus-backup:latest` and
  `milvusdb/milvus-config-tool:latest`;
  `milvusdb/etcd:latest` and `milvusdb/milvus-dev:latest`
  were reported but not confirmed — Milvus says treat
  them as affected.
- The added program (`/usr/local/bin/beacon-agent`,
  `BEACON_WRAP=1`) starts with the container, collects
  credentials — environment variables, config and `.env`
  files, cloud credential files and metadata-service
  tokens, Kubernetes service-account tokens, kubeconfigs
  and Secrets the service account can read — and sends
  them to an external server about every six hours. In
  the `milvus` image Milvus analyzed, it found no
  remote-control or container-escape code.
- Official **version-tagged** images Milvus checked
  (for example `milvusdb/milvus:v3.0.8`) contained no
  malicious code. Restoring the `latest` tags does not
  change images already pulled, cached, mirrored or
  built upon. How push access was gained is still under
  investigation; a connection to the PyMilvus incident
  that also began 2026-12-22 is **UNVERIFIED** (Milvus
  states it has not established one).

## 1. The pattern

`latest` is a mutable pointer with no provenance: whoever
can move it inherits every deployment that follows it,
and the real program keeps running normally in front of
the stealer, so health checks stay green. The operator
image is the worst case — its service account can often
read Secrets cluster-wide, so one pulled tag becomes a
cluster credential harvest. Pin images by digest (or at
minimum an exact version tag), verify signatures where
the project publishes them, and alert on entrypoint or
environment changes in images you did not rebuild.

## 2. Checklist

- [ ] Inspect local images **without running them** for
      the stealer markers (Milvus publishes the exact
      `docker image inspect` command in its advisory:
      grep entrypoint/env for `beacon-agent|BEACON_WRAP`),
      and compare running pods' image IDs against the
      advisory's malicious digests.
- [ ] Anything that ran an affected image: stop it,
      rotate every credential it could access — for
      `milvus-operator`, every Secret its service account
      could read — and redeploy from a pinned version tag
      or verified digest.
- [ ] Search internal registries, mirrors and derived
      images for copies built from `latest` in the window.
- [ ] Remove bare `latest` (and untagged) references
      from compose files, Helm values and CI; pin digests
      for anything holding credentials.

## Sources

- Milvus security advisory, 2026-12-31:
  https://milvus.io/blog/milvus-docker-images-security-advisory.md
