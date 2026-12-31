# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — repository validation tooling

PYTHON := .venv/bin/python
# A download is repeated when the server does not answer, refuses the connection or is unavailable for a moment.
DOWNLOAD := curl --fail --location --silent --show-error --retry 4 --retry-connrefused --retry-max-time 120 --max-time 60
.DEFAULT_GOAL := metadata
.PHONY: metadata inventory source workflows dependencies docs lint types preflight
metadata:
	$(PYTHON) tools/check_repository_metadata.py --root . --json
inventory:
	$(PYTHON) tools/check_repository_inventory.py --root . --json
source:
	$(PYTHON) tools/check_source_provenance.py --root . --json
workflows:
	$(PYTHON) tools/check_workflow_policy.py --root . --json
dependencies:
	$(PYTHON) tools/check_dependency_alignment.py --root . --json
docs:
	$(PYTHON) tools/check_documentation.py --root . --json
lint:
	$(PYTHON) -m ruff check src tools tests
	$(PYTHON) -m ruff format --check src tools tests
types:
	$(PYTHON) -m mypy --strict src tools tests
preflight:
	$(PYTHON) tools/preflight.py --root . --profile local-scaffold --json

.PHONY: native-tools
native-tools:
	mkdir -p .tool-cache/native/actionlint
	$(DOWNLOAD) --output .tool-cache/native/actionlint.tar.gz https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz
	printf '%s\n' '8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8  .tool-cache/native/actionlint.tar.gz' | sha256sum --check --status
	tar -xzf .tool-cache/native/actionlint.tar.gz -C .tool-cache/native/actionlint actionlint
	printf '%s\n' 'c872d6db8c6bf83a8eaa704fc93999f027d55dffbc63b8a6abdccb47df5f4cd4  .tool-cache/native/actionlint/actionlint' | sha256sum --check --status
	rm -- .tool-cache/native/actionlint.tar.gz
	mkdir -p .tool-cache/native/gitleaks
	$(DOWNLOAD) --output .tool-cache/native/gitleaks.tar.gz https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz
	printf '%s\n' '551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb  .tool-cache/native/gitleaks.tar.gz' | sha256sum --check --status
	tar -xzf .tool-cache/native/gitleaks.tar.gz -C .tool-cache/native/gitleaks gitleaks
	printf '%s\n' '88f91962aa2f93ac6ab281d553b9e125f5197bbbce38f9f2437f7299c32e5509  .tool-cache/native/gitleaks/gitleaks' | sha256sum --check --status
	rm -- .tool-cache/native/gitleaks.tar.gz

# The package on every interpreter that it declares. The two packages without an index come from the commit of Spike Log's
# release: it holds the wheel of the toolkit and the digest of the builder, and its own wheel, built again, has to be the pinned one.
DECLARED_PYTHONS := 3.13.18 3.14.11 3.15.3
RELEASES := .tool-cache/releases
.PHONY: declared-interpreters
declared-interpreters:
	rm -rf -- $(RELEASES)
	mkdir -p $(RELEASES)/wheels
	for pause in 5 15 45 0; do git clone --quiet --no-checkout https://github.com/anulum/spike-log $(RELEASES)/spike-log && exit; sleep "$$pause"; done; exit 1
	git -C $(RELEASES)/spike-log checkout --quiet --detach "$$(sed -n 's/^spike-log @ .*@//p' requirements-runtime.in)"
	cp $(RELEASES)/spike-log/vendor/environment-inputs/*.whl $(RELEASES)/wheels/
	uv build --quiet --wheel --python 3.13.18 --build-constraints $(RELEASES)/spike-log/requirements-dev.txt --require-hashes --out-dir $(RELEASES)/own .
	cd $(RELEASES)/spike-log && SOURCE_DATE_EPOCH="$$(git log -1 --format=%ct)" uv build --quiet --wheel --python 3.13.18 --build-constraints requirements-dev.txt --require-hashes --out-dir $(CURDIR)/$(RELEASES)/wheels .
	set -e; for version in $(DECLARED_PYTHONS); do \
		uv venv --quiet --python "$$version" "$(RELEASES)/$$version"; \
		uv pip install --quiet --python "$(RELEASES)/$$version/bin/python" --no-deps --require-hashes --only-binary :all: --default-index https://pypi.org/simple --find-links $(RELEASES)/wheels -r requirements-runtime.txt; \
		uv pip install --quiet --python "$(RELEASES)/$$version/bin/python" --no-deps $(RELEASES)/own/*.whl; \
		uv pip check --python "$(RELEASES)/$$version/bin/python"; \
		"$(RELEASES)/$$version/bin/python" -I -W error -c 'import importlib.metadata, platform, evidence_manifest_toolkit, spike_format_bridge, spike_log; assert importlib.metadata.version("spike-format-bridge") == spike_format_bridge.__version__; print(platform.python_version(), spike_format_bridge.__version__)'; \
	done
