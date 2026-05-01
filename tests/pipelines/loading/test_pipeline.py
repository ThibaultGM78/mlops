from kedro.runner import SequentialRunner

from purchase_predict.pipelines.loading.pipeline import create_pipeline


def test_pipeline(catalog_test):
    runner = SequentialRunner()
    pipeline = create_pipeline()
    runner.run(pipeline, catalog_test)
