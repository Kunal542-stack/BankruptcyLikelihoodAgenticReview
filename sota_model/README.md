# New XGBoost Model (2009 to 2026)

Compared to the version from early October, not only do we cover more years, but we have more features from the 10-K and 10-Q filings, the late filing notices (NT 10-K, NT 10-Q), text searches, and more. 
We have our xgboost model with 130 features built in xgboost_model.ipynb, and from there, we use feature reduction to make our final xgboost model with 78 features. 
The probabilities are in `langgraph_agent/inputs/model_scores_calibrated.csv`.

## Files, in the order they run

1. `collect_data.ipynb`: downloads the SEC Financial Statement Data Sets (2009 Q1 to 2026 Q3) and the SEC full text search results (bankruptcy 8-Ks for the labels, late filing notices, warning phrases in 10-Ks and 10-Qs) into `data/`. These can be found in data/efts and data/zips respectively. Only data/efts is in the github repo due to the size of the files
2. `build_dataframe.ipynb`: one row per 10-K or 10-Q, the labels and the 130 features. Saves `model_dataframe_2009_to_2026.pkl`, which all of the proceeding files use to some degree. This is the most dense file within sota_model due to how many features we are extracting from the data to build the dataframe.
3. `xgboost_model.ipynb`: the walk forward test, the calibration (isotonic or Platt, whichever has the lower log loss) resulting in the creation of the XGBoost model with 130 features. 
4. `feature_reduction.ipynb`: The feature reduction process, where at the very end final_features.json is created, which is a list of the 78 features we would be keeping. This is used in `final_model_test.ipynb` 
5. `final_model_test.ipynb`: This is where we create the new version of the xgboost model with 78 features. We also save the test score results so we can compare model performance in `test_analysis.ipynb`
6. `test_analysis.ipynb`: Here, we compare the various models, such as logistic regression, xgboost with 130 features, and xgboost with 78 features so that the model quality is clear. 

The SEC asks for a name and email with every request, so set it before starting Jupyter:

```bash
export SEC_USER_AGENT="Your Name your.email@school.edu"
```

Alternatively, if are fine with setting this variable within the notebook itself, there is a cell at the top of collect_data.ipynb where you can input the variable information yourself there.

The full text search results are already in `data/efts/` (85 MB), so when running `collect_data.ipynb`, that search is skipped and the zip files are downloaded (about 7 GB, not in the repo). The `model_dataframe_2009_to_2026.pkl` file is not in the repo either, so running build_dataframe.ipynb is mandatory. Aside from that, everything else that is created by running these files should already exist in the repo.


## Collecting The Data

Pull from SEC edgar as well as the quarterly data that is publicly available, and put them within the data folder. They will be used primarily to build our dataframe.

## Building The Data Frame

Here, we use the contents in the data folder to build our dataframe. We look for specific tags, key words and phrases from SEC Edgar, and calculate various other features by creating ratios or following respected formulas such as the Altman Z Score. The contents are saved as `model_dataframe_2009_to_2026.pkl`, so running this file is very important. 

## The test for the 130 feature XGBoost model

Walk forward by year: the reports of each two test years are scored by a model trained on reports filed 2 or more years before, so their answers were already known. Nothing from after the filing was made is used for its features.

## Results (Platt calibration was kept)

| Test years | Brier | Log loss | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| 2016 to 2021 | 0.0067 | 0.0328 | 0.158 | 0.885 |
| 2023 to 2025 | 0.0086 | 0.039 | 0.148 | 0.911 |

Under 1% of reports are followed by a bankruptcy (0.7% in 2016 to 2021), so a random model has a PR-AUC of about 0.007.

## Feature Reduction Process (78 Features Are Kept)

First, we look at pairs of features, and the corresponding Spearman Correlation Coefficient, and start one feature per pair while keeping the feature that has the highest |SHAP|. From there, we start a loop where we drop features with the lowest |SHAP|, check the resulting PR-AUC, where the drop in PR-AUC should be less than 0.005 to be accepted. At the end, we create `final_features.json`, which is used in final_model_test to create the final XGBoost model.

## Creating The Final XGBoost Model

Here, we create the 78 feature XGBoost model, and compare metrics between this new model, the original XGBoost model, and logistic regression as the baseline

| Model                             | ROC-AUC | PR-AUC |
|-----------------------------------|---------|--------|
| Logistic Regression, 129 Features | 0.9046  | 0.1235 |
| XGBoost, 129 Features             | 0.9136  | 0.1512 |
| XGBoost, 78 Features              | 0.9154  | 0.1534 |

## Doing Some Extra Testing

Aside from examining the precision and recall curve, and seeing how results change based on the threshold of bankruptcy, we also make a balanced test dataset so we can determine if the PR-AUC and ROC-AUC from the 78 feature version of XGBoost is from the dataset or our model. We also use the balanced dataset to report other metrics like F1, accuracy, precision, and recall, as well as making a confusion matrix. Finally, we check different ways for handling the data imbalance, such as oversampling, undersampling, and applying class weights. We found that applying class weights was the best approach.

| Balanced Test Set Precision | Balanced Test Set Recall | Balanced Test Set F1 | Balanced Test Set Accuracy |
|-----------------------------|--------------------------|----------------------|----------------------------|
| 0.856                       | 0.823                    | 0.839                | 0.842                      |

The Confusion Matrix is down below

|                   | predicted healthy	| predicted bankrupt |
|-------------------|---|---|
| actually healthy  | 517 | 83 |
| actually bankrupt | 106 | 494 |

Finally, we have the metrics for the different methods regarding the imbalance. In the end, we decided class weights was the best approach.

| Method        | ROC-AUC | PR-AUC |
|---------------|---------|--------|
| class weights | 0.915   | 0.153  |
| oversampling  | 0.902   | 0.139  |
| undersampling | 0.920   | 0.139  |
