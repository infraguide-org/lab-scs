# Source: https://github.com/infraguide-org/lab-scs
# Copyright (c) 2026 infraguide.org, MIT License
"""Manager profile, for the server set up by scripts/infra/manager.sh."""
import ipaddress

import pytest

def test_tmuxp_present(host):
    # installed with pipx for deploy into ~/.local/bin, a login shell puts it on PATH
    cmd = host.run("bash -lc 'tmuxp --version'")
    assert cmd.rc == 0, cmd.stderr


# airgapped: soft, create-vm sets the proxy in /etc/profile.d/proxy.sh,
# testinfra runs commands without a login shell, so they go through bash -l
def test_curl_ifconfig_io_via_proxy(host):
    # ifconfig.io answers with the public IP of the caller, here the proxy
    cmd = host.run("bash -lc 'curl -sS -v --max-time 10 ifconfig.io'")
    assert cmd.rc == 0, cmd.stderr
    # curl -v names the proxy it took from the environment
    assert "Uses proxy env variable" in cmd.stderr, cmd.stderr
    try:
        ipaddress.ip_address(cmd.stdout.strip())
    except ValueError:
        pytest.fail(f"curl ifconfig.io: {cmd.stdout!r}")


# manager.sh unpacks lab-scs and lab-scs-config as tarballs, not as git clones
LAB_DIR = "/home/deploy/lab-scs"


def test_lab_dir_present(host):
    lab_dir = host.file(LAB_DIR)
    assert lab_dir.is_directory
    assert lab_dir.user == "deploy"


@pytest.mark.parametrize("path", [
    "conf/tmuxp.yaml",                           # lab-scs, used by lab-stack
    "deploy/openstack-cli/requirements.txt",     # lab-scs, venv openstack
    "deploy/openstack/gilt.yml",                 # lab-scs-config, the submodule
])
def test_lab_dir_content(host, path):
    assert host.file(f"{LAB_DIR}/{path}").is_file
