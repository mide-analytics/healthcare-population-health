// fact_ltc - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_ltc.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"month_start", type date}, {"practice_code", type text}, {"condition_code", type text}, {"list_denominator", Int64.Type}, {"register", Int64.Type}, {"expected_register", type number}, {"ind_denominator", type number}, {"ind_numerator", type number}}, "en-US")
in
    Typed
