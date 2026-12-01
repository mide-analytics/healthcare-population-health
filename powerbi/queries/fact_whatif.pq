// fact_whatif - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_whatif.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"bp_uplift", Int64.Type}, {"month_start", type date}, {"month_label", type text}, {"month_order", Int64.Type}, {"pcn_id", type text}, {"is_projection", Int64.Type}, {"hyp_denominator", type number}, {"treated_baseline", type number}, {"treated_scenario", type number}, {"extra_treated", type number}, {"strokes_avoided_5y", type number}, {"mi_avoided_5y", type number}}, "en-US")
in
    Typed
