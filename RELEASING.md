# Reviewing and distributing images

## Build without publishing

From main, use **Actions → Build and compare**. For example, with GitHub CLI
in this checkout run the following.

```sh
gh workflow run build.yml --ref main -f services=nginx,redis -f bincfi=0.5.0
gh run list --workflow build.yml
```

A blank version selects the catalog pin. A tag override is for one service.
Each selected service runs independently. Review the Actions summary and
download its evidence artifact within 14 days. Compare the report's upstream
digest, versions, user IDs, sizes, restarts and workload results. Check the
SPDX inventory and review runtime modules. To reproduce the inventory after
local verification, install Syft 1.58.0 and run `python3 -m lib.candidate nginx`.
This writes an image archive under the ignored build directory.

For services without distribution approval, the build uploads only reports, SPDX inventories and checksums.
Approved builds at the catalog pins also upload tested archives.
Override builds and builds with a different wheel cannot be promoted.

## Enable a service after review

1. Review each upstream version, digest, startup script, service guide and
   test profile. Update the PyPI wheel digest in the same change if needed.
   Complete redistribution review for the base, generated binaries, loader
   and dependencies. Provide notices and corresponding source at a durable
   HTTPS URL. A software inventory alone does not satisfy this step.
2. In a reviewed change set the service status to `verified`, set `sources`
   to the public release URL in this repository, set `source_sha256` to the
   digest of its SERVICE-sources.tar asset and explicitly enable `publish = true`. This authorizes
   **public distribution of the tested archive through Actions artifacts**
   for that service on pinned builds. Keep it false until review is complete.
   Verify the recorded package inventory and shipped notices against the
   pinned image. See [the NGINX guide](images/nginx/README.md).
3. Configure the GitHub environment `ghcr` with required reviewers and allow
   deployments only from main. Review repository package permissions.
4. Run a fresh pinned build on main. Keep the successful run ID and check the
   archive and evidence for that attempt. A failed matrix, expired artifact,
   missing reviewer rule or later main commit blocks publication.

## Promote tested images

Select **Actions → Publish reviewed image** on main and enter the service
or a comma-separated list of services from one successful build and enter
the build run ID. Each service is checked separately and receives its own
publication job and concurrency lock. Review the environment request against the run and commit.
The job rechecks the build origin, attempt, checksums, catalog and image
identity. It loads the saved archive without rebuilding.

The workflow targets `ghcr.io/bincfi/SERVICE:APP-bincfiVERSION-rRUN_ID`.
It refuses to replace this tag with another image. It pulls the tag and
digest without credentials and reruns both protected profiles. Only then
does it move the `APP` alias for that exact application version. Once that
alias passes anonymous digest verification, the same job automatically
updates `ghcr.io/bincfi/SERVICE:latest` and checks its public digest.
Neither alias can move to an older build run. The job then creates a
GitHub release named `SERVICE-rRUN_ID` with `release.json`, evidence,
checksums and the inventory. Use the digest from `release.json` to pin a deployment.

For releases published before this integration, **Restore missing latest tags**
can initialize the aliases once on main with the same environment approval.
It checks the current catalog, source archive, release metadata and public
tags, then repeats both protected profiles per service. It never replaces an
existing tag. Future publications need no separate step.

## Failure and rollback

A first GHCR push can leave a private package. If the anonymous pull
returns unauthorized, the job logs a package settings link and retries
for ten minutes before failing. No alias moves until public verification
passes. Open the service under [organization packages](https://github.com/orgs/bincfi/packages)
and select **Package settings**. For example, see [NGINX](https://github.com/orgs/bincfi/packages/container/nginx/settings),
[Redis](https://github.com/orgs/bincfi/packages/container/redis/settings),
[Valkey](https://github.com/orgs/bincfi/packages/container/valkey/settings)
or [Memcached](https://github.com/orgs/bincfi/packages/container/memcached/settings).
After checking the intended package and its contents, its owner can use
**Change visibility → Public**. [GitHub makes this irreversible](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility).
Rerun the failed publication with the same candidate while main still
matches. If main has advanced, run a fresh pinned build and use the new ID. A stopped release
can leave a versioned tag. If a failure happens after alias movement, check
its digest before retrying. Do not replace an existing versioned tag.
For immediate rollback, restore the prior digest in the deployment and
check data compatibility before restarting. For a corrected release use a
fresh reviewed build. Mark an unsuitable catalog entry blocked and disable
publication. No scheduled rebuilds or upstream repository changes are required.
