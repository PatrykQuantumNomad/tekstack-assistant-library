# OpenAI Utils

We created a wrapper around the OpenAI library.
In an effort to standardize the use of OpenAI library and
build additional common functionality that will be
reused in multiple projects.

## Python Environment

Use pyenv to create new venv

```
pyenv virtualenv 3.9.12 openai-system
```

Activate the new venv

```
pyenv activate openai-system
```

Set the pyenv version as local for this directory

```
pyenv local openai-system
```

## Install Poetry

```
pip install -U pip setuptools
pip install poetry
```

## Build and Publish

Build the project using poetry.

```
rm -rf dist && poetry build
```

```
pip install twine
```

Use gcloud command with service account file to generate .pypirc and pip.conf files.

```
gcloud artifacts print-settings python \
    --project=tcinc-dev \
    --repository=tekstack-python-repo \
    --location=northamerica-northeast1 \
    --json-key=tcinc-dev-5114e402a121.json
```

Use pip conf command to configure pip.

```
pip config add global.extra-index-url your-value
```

Publish the project with twine.

```
twine upload --repository-url https://northamerica-northeast1-python.pkg.dev/tcinc-dev/tekstack-python-repo/  dist/*
```

## Add stubs

```
poetry run stubgen -p openai_utils -o out/ && cp -rf out/* src/
```

## Run to publish

```
poetry run stubgen -p openai_utils -o out/ && cp -rf out/* src/
rm -rf dist && poetry build
twine upload --repository-url https://northamerica-northeast1-python.pkg.dev/tcinc-dev/tekstack-python-repo/  dist/*
```
