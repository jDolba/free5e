# Local cs-CZ localization scaffold commands (fork-local; upstream CI does not use this file).
# All commands are read-only towards the repo except: build/ (outputs, logs, caches)
# and the explicit `l10n-status-md` target (writes cs-CZ/STATUS.md).
# Docs: localization/SETUP.md

PY        ?= python3
L10N      := cd tools/l10n && PYTHONDONTWRITEBYTECODE=1 $(PY) -m free5e_l10n
IMAGE     := $(shell $(PY) -c "import json;d=json.load(open('localization/config/toolchain.lock.json'));print(d['docker_image']+'@'+d['docker_image_digest'])")
BOOK      ?= Characters_Codex
FORMATS   ?= validate,pdf,html
SCRIPTS   ?= upstream
OLD       ?= $(shell $(PY) -c "import json;print(json.load(open('localization/config/l10n.json'))['baseline_rev'])")
PORT      ?= 8765

.PHONY: l10n-help l10n-setup l10n-toolchain-versions l10n-test l10n-validate l10n-validate-strict \
        l10n-inventory l10n-diff l10n-status l10n-status-md l10n-build l10n-build-en l10n-build-en-all-formats \
        l10n-build-fixture l10n-build-fixture-patched l10n-repro l10n-qa l10n-autoid-oracle l10n-upstream-check l10n-serve-html

l10n-help:
	@grep -E '^l10n-[a-z-]+:.*##' Makefile | sed 's/:.*##/\t/' | column -t -s "$$(printf '\t')"

l10n-setup: ## check host tools and pull the pinned upstream build image (read-only download)
	@command -v docker >/dev/null || { echo "docker missing"; exit 1; }
	@for t in pdfinfo pdffonts pdftotext pdftoppm montage patch git; do command -v $$t >/dev/null || { echo "missing host tool: $$t"; exit 1; }; done
	@$(PY) -c "import sys; assert sys.version_info >= (3, 11), sys.version"
	docker pull $(IMAGE)
	@echo "setup OK (image $(IMAGE))"

l10n-toolchain-versions: ## print tool versions inside the pinned image
	docker run --rm --network none --entrypoint bash $(IMAGE) -c 'ruby -v; gem list | grep -E "^(asciidoctor|kramdown|prawn|ttfunk|pdf-core)"; pandoc --version | head -1; sass --version; java -jar /free5e/epubcheck/epubcheck.jar --version 2>&1 | head -1'

l10n-test: ## unit tests (incl. negative tests) - stdlib only
	cd tools/l10n && PYTHONDONTWRITEBYTECODE=1 $(PY) -m unittest discover -s tests -t .

l10n-validate: ## validate all books; fail only on errors not in known-upstream-issues.json
	$(L10N) validate --allow-known

l10n-validate-strict: ## validate all books; any error fails
	$(L10N) validate

l10n-inventory: ## section inventory (stable IDs + hashes) -> build/inventory/en-US.json
	$(L10N) inventory --language en-US --json build/inventory/en-US.json

l10n-diff: ## section changes OLD..HEAD (default OLD = baseline_rev) -> build/inventory/diff.json
	$(L10N) diff --language en-US --old $(OLD) --new HEAD --json build/inventory/diff.json

l10n-status: ## translation coverage (TM based, fixture excluded)
	$(L10N) status --json build/status/cs-CZ.json

l10n-status-md: ## regenerate cs-CZ/STATUS.md
	$(L10N) status --markdown cs-CZ/STATUS.md

l10n-build: ## build one book: make l10n-build BOOK=Characters_Codex FORMATS=pdf,html [SCRIPTS=patched]
	$(L10N) build --book $(BOOK) --formats $(FORMATS) --scripts $(SCRIPTS)

l10n-build-en: ## build all en-US books (FORMATS, default validate,pdf,html)
	$(L10N) build --language en-US --formats $(FORMATS) --scripts $(SCRIPTS)

l10n-build-en-all-formats: ## all en-US books in every format the upstream pipeline supports
	$(L10N) build --language en-US --formats validate,pdf,html,epub,md,docbook,docx,odt,latex

l10n-build-fixture: ## cs-CZ TEST fixture, upstream scripts (Czech captions NOT applied: upstream bug)
	$(L10N) build --book TEST_Cestina_Fixture --formats validate,pdf,html,epub,docbook,docx,odt

l10n-build-fixture-patched: ## cs-CZ TEST fixture with localization/patches applied -> build/out-patched
	$(L10N) build --book TEST_Cestina_Fixture --formats validate,pdf,html,epub,docbook,docx,odt --scripts patched --out build/out-patched --label patched

l10n-repro: ## build BOOK twice (build/repro-1, build/repro-2) and compare hashes
	$(L10N) repro --book $(BOOK) --formats $(FORMATS)

l10n-qa: ## PDF/HTML QA + PNG pages/contact sheets -> build/qa/<lang>/<book>/ (+ build/qa-patched for the patched fixture)
	@rc=0; ($(L10N) qa) || rc=1; \
	if [ -d build/out-patched ]; then ($(L10N) qa --book TEST_Cestina_Fixture --out build/out-patched --qa-dir build/qa-patched) || rc=1; fi; \
	exit $$rc

UPSTREAM  ?= upstream/main

l10n-upstream-check: ## fetch upstream (read-only) and report changes since baseline_rev -> build/upstream/
	git fetch upstream --tags --quiet
	@mkdir -p build/upstream
	@echo "baseline: $(OLD)"; echo "upstream: $$(git rev-parse $(UPSTREAM))"
	@echo "--- new upstream commits since baseline:"; git log --oneline --no-merges $(OLD)..$(UPSTREAM) | tee build/upstream/commits.txt | head -40
	@echo "--- changed files in books/CI/scripts:"; git diff --stat $(OLD) $(UPSTREAM) -- en-US .github css assets/fonts TRANSLATION_GUIDE.md | tail -15
	$(L10N) diff --language en-US --old $(OLD) --new $(UPSTREAM) --json build/upstream/sections-diff.json
	$(L10N) status --rev $(UPSTREAM) --json build/upstream/status-at-upstream.json

l10n-autoid-oracle: ## check stable-ID emulation against real kramdoc ids of built books
	$(L10N) oracle --json build/logs/autoid-oracle.json

l10n-serve-html: ## serve build/out on http://127.0.0.1:$(PORT)/ (loopback only)
	cd build/out && $(PY) -m http.server --bind 127.0.0.1 $(PORT)
