# lab-scs

Deploy and operate a Sovereign Cloud Stack (SCS) cloud with OSISM.
The lab runs on one bare-metal host, the cluster nodes are virtual machines.

This repository holds the configuration, the deployment code, the modules and the slides of the lab.
The hypervisor, the networks and the virtual machines of the environment are created with
[setup-sandbox](https://github.com/infraguide-org/setup-sandbox). This repository is used to:
* Deploy SCS on the virtual machines
* Create and publish the slides
* Run the workshop using the slides

## Quick start
The OSISM configuration is a submodule, clone with it:

```bash
git clone --recurse-submodules https://github.com/infraguide-org/lab-scs.git
cd lab-scs
make init     # submodule update --init, also for a clone without --recurse-submodules
make update   # pull the latest commit of the submodule
make status   # submodule and working tree status
```

## Repository layout
| Path | Content |
|---|---|
| `conf/` | `meta.yaml` - the labs this one builds on, `env/` - network and host layout of the environment, `render/` - what the network diagrams show, `tmuxp/` - tmux session with a window per host group; merged with the ones of the dependencies, see [conf/](https://github.com/infraguide-org/setup-sandbox/tree/main/conf) of setup-sandbox. The cloud-init of the bare-metal host is `conf/user-data.yaml` of setup-sandbox, the same for every lab |
| `deploy/openstack/` | submodule [lab-scs-config](https://github.com/infraguide-org/lab-scs-config), the OSISM configuration repository |
| `deploy/openstack-cli/` | `requirements.txt` - OpenStack clients for the venv on the manager |
| `modules/` | additional modules, none yet |
| `scripts/` | `create-env.sh` - creates the lab environment on the sandbox, `infra/` - setup scripts of the nodes (`manager.sh`, `testing.sh`) |
| `slides/` | slide sources (`src`) and the scripts that build the decks (`build.sh`) and the index page with `index.json` (`make-index.sh`) in `scripts` |
| `status/` | `build.yml` - result of the automatic lab build, shown on the lab page |
| `tests/` | testinfra profiles of the nodes (`testinfra/manager`) |

Repository conventions: [lab-template](https://github.com/infraguide-org/lab-template).

## Environment
Overview, rendered from `conf/env/` (merged with the ones of the dependencies) and `conf/render/net-diagram.yaml` by the slides workflow:

![Environment](https://infraguide-org.github.io/lab-scs/assets/scs/env.svg)

The scripts that draw the diagrams are in [setup-sandbox](https://github.com/infraguide-org/setup-sandbox) (`scripts/draw`).
To render the diagrams locally (needs python3 with PyYAML), with the configs merged first:

```bash
/infraguide/setup-sandbox/scripts/merge-lab-conf . /tmp/lab
/infraguide/setup-sandbox/scripts/draw/net-diagrams.sh /tmp/lab/env.yaml /tmp/lab/conf/render/net-diagram.yaml slides/src/assets/scs
```

## Slides
The slides are published on GitHub Pages: [infraguide-org.github.io/lab-scs](https://infraguide-org.github.io/lab-scs/)

| Deck | Content | Files |
|---|---|---|
| Introduction | OpenStack and Ceph introduction | `slides-introduction` |
| Deploy | Deploy and operate the cloud | `slides-deploy` |
| Automation | Automating the cloud with cloud-init, Ansible and Terraform | `slides-automation` |
| Testing | Automated testing of the cloud | `slides-testing` |

Every deck is available as HTML, PDF and PPTX, for example
`https://infraguide-org.github.io/lab-scs/slides-deploy.pdf`.
[`index.json`](https://infraguide-org.github.io/lab-scs/index.json) lists the decks in their order, all files, the hosts of the environment (`hosts`), the path of the environment diagram (`diagram`) and the diagrams per network (`focus_diagrams`: `id`, `label`, `path`) in a machine-readable form.

## Lab page
The page at [infraguide-org.github.io/lab-scs](https://infraguide-org.github.io/lab-scs/) is generated from files in this repository.
`slides/scripts/make-index.sh` writes the page and `index.json`, the infraguide.org build reads `index.json`.

| Section | Source | Content |
|---|---|---|
| Slides | `slides/src/*.md` | The decks, ordered by the `order` field in their front matter |
| Environment | `conf/env/` (merged), `conf/render/net-diagram.yaml` | Network diagram `assets/scs/env.svg`, listed as `diagram` in `index.json`, and one diagram per network in focus mode (`env-<id>.svg`), listed as `focus_diagrams` |
| Hosts | `conf/env/` (`server_conf`, merged) | Infrastructure and lab hosts with vCPU, RAM, disks and air-gap setting, listed as `hosts` in `index.json` |
| Build | `status/build.yml` | Result of the automatic lab build |

Hosts directly in the base domain (`<host>.lab.nfgd.net`) are infrastructure, hosts in a sub-domain
(`<host>.<sub>.lab.nfgd.net`) are the lab environment. infraguide.org adds up the vCPUs, RAM and disks
of all hosts and shows the sum as the resources the lab needs.

### status/build.yml
Written by the build job on `main`, a push to `status/` republishes the page.

```yaml
date: 2026-10-05
node: node61
duration: 4306 sec
checks:
  - name: nodes_created
    text: Nodes created        # shown as is
    status: passed             # passed, failed or any other value for pending
```

The colors are derived from `status`, the file has no `color` field.

## How to create slides
The sources are Markdown files in `slides/src`, rendered with [Marp](https://marp.app/).
Build them with `slides/scripts/build.sh`, which runs Marp and copies `slides/src/assets`
next to the output - the generated HTML loads the pictures from there:

```bash
slides/scripts/build.sh                            # html, the default
slides/scripts/build.sh slides/src html pdf pptx   # all formats, as the workflow builds them
```

The output goes to `slides/dist`. PDF and PPTX take noticeably longer than HTML, so they
are built only when asked for. The script calls `marp` from `$PATH` and falls back to
`npx @marp-team/marp-cli@4`; set `MARP` to pick another command.

Every push to `main` that changes `slides/src`, `slides/scripts`, `conf/`, `status/` or the workflow itself builds the slides and the index page
and publishes them with `.github/workflows/slides.yml`, which can also be started manually.
The order of the decks is set by the `order` field in the front matter of each deck.
