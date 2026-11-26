.PHONY: test demo serve docker
export PYTHONPATH := src
test:
	python -m unittest discover -s tests -v
demo:
	python -m wafr assess examples/evidence --waivers examples/waivers.json --out out
serve:
	python -m wafr serve --evidence examples/evidence --waivers examples/waivers.json
docker:
	docker build -t cloud-wafr . && docker run --rm -p 8080:8080 cloud-wafr
