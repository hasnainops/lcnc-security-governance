# ARC-I31/I32 - Deployment Image Reconciliation

## Disposition

MITIGATED - Local operational configuration reconciled.

Dependency upgrades and portable deployment packaging remain OPEN.

Acceptance date: 2026-11-25 UTC.

Architecture checkpoint: 68c47cb5978e15602a0afb018b535ce120621d6d

## Root cause

Commit 52f56ff updated grouped Docker Compose dependencies.
Six running containers retained their previous image references.
The newer configured references were unavailable locally.

## Accepted operational baseline

| Service | Running image tag | Target image | Upgrade status |
|---|---|---|---|
| appsmith | appsmith/appsmith-ce:v2.2 | appsmith/appsmith-ce:v2.4 | OPEN |
| grafana | grafana/grafana:13.1.3 | grafana/grafana:13.3.0 | OPEN |
| opa | openpolicyagent/opa:1.19.0 | openpolicyagent/opa:1.21.4 | OPEN |
| postgres | postgres:18.4-alpine | postgres:18.6-alpine | OPEN |
| prometheus | prom/prometheus:v3.13.2 | prom/prometheus:v3.15.1 | OPEN |
| sonarqube | sonarqube:26.7.0.124771-community | sonarqube:26.9.0.129388-community | OPEN |

## Immutable local image references

### appsmith

- Original image: appsmith/appsmith-ce:v2.2
- Repository digest: appsmith/appsmith-ce@sha256:dc17b968c88eebf42b85c2e22b97efb55f2339b2d685e48f804c5f87bdd9d4e5
- Local image ID: sha256:49eb0d0968011fbd455913876db70a26ff466e735053cab0a8cac349bbd40b29
- Pull policy: never

### grafana

- Original image: grafana/grafana:13.1.3
- Repository digest: grafana/grafana@sha256:ab5cb380e3ff3172d6c8bd2e7cfd31cce977d2881b260e1f5bc089bf0b759b43
- Local image ID: sha256:6ab635abac7deacbd439a1aaaa9eecda701af8088308054cefd19b2e800ec397
- Pull policy: never

### opa

- Original image: openpolicyagent/opa:1.19.0
- Repository digest: openpolicyagent/opa@sha256:8523599954435a3659954ad51ee0304d22bd97576f16cdb02e5e39f38ff3962a
- Local image ID: sha256:8cdf42e73fb8c03468f4a387e47f9e4239aa6c3c5323400ef17ecc87abe7ee94
- Pull policy: never

### postgres

- Original image: postgres:18.4-alpine
- Repository digest: postgres@sha256:9a8afca54e7861fd90fab5fdf4c42477a6b1cb7d293595148e674e0a3181de15
- Local image ID: sha256:db676a0ed906c00f55020fb8999e4fb30c598bf5c3b5c188630aef2812d3f11d
- Pull policy: never

### prometheus

- Original image: prom/prometheus:v3.13.2
- Repository digest: prom/prometheus@sha256:508729e0e2d18e11fd742a5a5ca70e557b940a93948c3c95fd0123a6fd538b69
- Local image ID: sha256:26bf7bb2ea9e4394b01ea4bd704e802ad4544eea9b2bc95a5dad244b342142d5
- Pull policy: never

### sonarqube

- Original image: sonarqube:26.7.0.124771-community
- Repository digest: sonarqube@sha256:d4899d380ad9d7b63ebaa751e047f5a4f064f8902cdf7c1a3c3c96f7d71600ed
- Local image ID: sha256:ab483559746cca36f446dde531f951a6d2ea010bf7a4a938dea24cd43e55c565
- Pull policy: never

## Operational acceptance

- Six repository digests resolved to the existing running images.
- All 20 configured services preserved.
- Other 14 service configurations unchanged.
- All 20 running container identities preserved.
- No images pulled, rebuilt or deployed.
- No database migration or deliberate credential changes.
- No dependency upgrades performed.

## Deployment configuration order

1. docker-compose.yml
2. .git/cr002-lo6-operational-rollout/deployment.compose.yml
3. .git/arc-f21-discovery-rollout/deployment.compose.yml
4. .git/arc-i31-image-reconciliation/deployment.compose.yml

Controlled deployments must preserve all four configuration layers.
An unqualified Compose deployment can bypass accepted overrides.

## Evidence integrity

Baseline receipt SHA-256: aed54517fa4fd72bc4f629d2c43db6669b74928173b11c79a54b8e0851934fe7

Deployment override SHA-256: 923a522756c5b988909f82db70ab25c1e7058405d9d136f35868ff6485cad54b

## Remaining acceptance boundaries

- The committed base Compose dependency targets remain unchanged.
- The six pending upgrades require compatibility and security assessment.
- Stateful upgrades require appropriate backup and recovery planning.
- Local image correspondence is not vulnerability certification.
- Local image references do not establish portable release provenance.
- The separately patched native Appsmith deployment remains a distinct boundary.
- All six upgrades require explicit disposition during Step 193 before final MVP freeze.

## Retained baseline receipt

    {
      "checkpoint": "68c47cb5978e15602a0afb018b535ce120621d6d",
      "dependency_update_commit": "52f56ff",
      "reconciled_services": {
        "appsmith": {
          "original_tag": "appsmith/appsmith-ce:v2.2",
          "repository_digest": "appsmith/appsmith-ce@sha256:dc17b968c88eebf42b85c2e22b97efb55f2339b2d685e48f804c5f87bdd9d4e5",
          "image_id": "sha256:49eb0d0968011fbd455913876db70a26ff466e735053cab0a8cac349bbd40b29"
        },
        "grafana": {
          "original_tag": "grafana/grafana:13.1.3",
          "repository_digest": "grafana/grafana@sha256:ab5cb380e3ff3172d6c8bd2e7cfd31cce977d2881b260e1f5bc089bf0b759b43",
          "image_id": "sha256:6ab635abac7deacbd439a1aaaa9eecda701af8088308054cefd19b2e800ec397"
        },
        "opa": {
          "original_tag": "openpolicyagent/opa:1.19.0",
          "repository_digest": "openpolicyagent/opa@sha256:8523599954435a3659954ad51ee0304d22bd97576f16cdb02e5e39f38ff3962a",
          "image_id": "sha256:8cdf42e73fb8c03468f4a387e47f9e4239aa6c3c5323400ef17ecc87abe7ee94"
        },
        "postgres": {
          "original_tag": "postgres:18.4-alpine",
          "repository_digest": "postgres@sha256:9a8afca54e7861fd90fab5fdf4c42477a6b1cb7d293595148e674e0a3181de15",
          "image_id": "sha256:db676a0ed906c00f55020fb8999e4fb30c598bf5c3b5c188630aef2812d3f11d"
        },
        "prometheus": {
          "original_tag": "prom/prometheus:v3.13.2",
          "repository_digest": "prom/prometheus@sha256:508729e0e2d18e11fd742a5a5ca70e557b940a93948c3c95fd0123a6fd538b69",
          "image_id": "sha256:26bf7bb2ea9e4394b01ea4bd704e802ad4544eea9b2bc95a5dad244b342142d5"
        },
        "sonarqube": {
          "original_tag": "sonarqube:26.7.0.124771-community",
          "repository_digest": "sonarqube@sha256:d4899d380ad9d7b63ebaa751e047f5a4f064f8902cdf7c1a3c3c96f7d71600ed",
          "image_id": "sha256:ab483559746cca36f446dde531f951a6d2ea010bf7a4a938dea24cd43e55c565"
        }
      },
      "containers_preserved": 20,
      "dependency_upgrades_performed": false
    }
