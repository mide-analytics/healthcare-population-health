// BP Uplift - helper table
let
    Source = Table.FromList({0..10}, Splitter.SplitByNothing(), {"BP Uplift (pts)"}),
    Typed = Table.TransformColumnTypes(Source, {{"BP Uplift (pts)", Int64.Type}})
in
    Typed
