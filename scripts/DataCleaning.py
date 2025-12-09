import pandas as pd
class DataCleaning:
    def handle_missing_values(self, df, strategy="mode"):
        if strategy == "mean":
            df.fillna(df.mean(numeric_only=True), inplace=True)
        elif strategy == "median":
            df.fillna(df.median(numeric_only=True), inplace=True)
        elif strategy == "mode":
            # mode() returns a DataFrame; select the first row
            df.fillna(df.mode().iloc[0], inplace=True)
        elif strategy == "drop":
            df.dropna(inplace=True)
        return df

    def remove_duplicates(self,df):
        return df.drop_duplicates()
    def fix_data_types(self,df):
        for col in df.columns:
            try:
                df[col]=pd.to_numeric(df[col])
            except ValueError:
                pass
        return df
    def clean_data(self,df):
        df=self.handle_missing_values(df)
        df=self.remove_duplicates(df)
        df=self.fix_data_types(df)
        return df

