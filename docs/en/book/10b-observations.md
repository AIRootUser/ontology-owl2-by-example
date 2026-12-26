# 10.2. Reuse a model for observations

[简体中文](../../zh-CN/book/10b-observations.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

A technician measures the battery in T101 twice. The log shows 18.2 V, then 17900 mV. Did the voltage go up? Before doing arithmetic, ask whether the technician swapped batteries between readings.

Attach two voltage values and two times directly to the drill. Now swap the times. Both histories produce exactly the same triples. No query can recover a pairing that was never recorded. This is the same problem we saw in Chapter 5 when we removed the loan record.

## Read a working model for its reusable parts

Open the [W3C phone barometer example](https://github.com/w3c/sdw/blob/7bd73ac1f7e19a252db2f68a6c0d6f96c0094687/ssn/integrated/examples/iphone_barometer-sosa.ttl#L20-L53). Find a phone, a sensor, the atmosphere and two observations. The phone hosts the sensor. The sensor makes observations about a property of the atmosphere. Starting at each observation keeps its time and result together.

| Question | SOSA term | Workshop example |
| --- | --- | --- |
| Which measurement happened? | `sosa:Observation` | r1 or r2 |
| Whose property was measured? | `sosa:hasFeatureOfInterest` | battery9 |
| Which property? | `sosa:observedProperty` | terminalVoltage |
| What took the reading? | `sosa:madeBySensor` | meter |
| What value came out? | `sosa:hasSimpleResult` | 18.2 or 17900 |
| When was the result ready? | `sosa:resultTime` | 09:00 or 10:00 UTC |

```mermaid
flowchart LR
    t["Drill T101"] -->|contains| b["Battery 9"]
    r1["Observation r1"] -->|feature| b
    r2["Observation r2"] -->|feature| b
    r1 -->|sensor| m["Meter"]
    r2 -->|sensor| m
    r1 --> x["09:00 · 18.2 V"]
    r2 --> y["10:00 · 17900 mV"]
```

The [local graph](../../../examples/fieldwork/readings.ttl) uses standard SOSA terms and two local properties, `:hasBattery` and `:unit`. Prefix spellings can change as long as they expand to the intended IRIs. Referencing terms here requires no network download. If your answers rely on upstream axioms, record which modules and versions you actually load.

## Trace one reading through the computation

The [query](../../../examples/fieldwork/volts.rq) follows the link from T101 to battery9 and selects observations of that battery's terminal voltage. A two-row lookup supplies conversion factors. In this exercise each observation has one number and one unit.

~~~sparql
VALUES (?unit ?factor) { (:volt 1.0) (:millivolt 0.001) }
BIND (?value * ?factor AS ?volts)
~~~

The first reading stays at 18.2 V. The second becomes 17.9 V after multiplication by 0.001. In result-time order the second reading is 0.3 V lower. These measurements alone cannot tell us why. Sorting the raw numbers would put 17900 above 18.2 even if both literals are valid decimals.

~~~sh
python examples/fieldwork/check.py
~~~

Read the last three checks. The first checks both values in order. The second substitutes an unknown unit, so only r1 survives the lookup. The third restores the unit and changes the second observation to another battery. Again only r1 remains. A production report should also list excluded records and reasons. A one-row result can otherwise look like evidence that only one reading was taken.

## Where do the assumptions break?

- **Time.** The meter samples at 09:00, computes a result at 09:05 and uploads at 09:20. Use 09:05 as the result time. Link the instant or interval the measurement describes through `sosa:phenomenonTime`. Record ingestion separately.
- **Replacement.** This example assumes a fixed installation. With replaceable batteries, record installation events and validity periods. Joining last month's measurements to today's parts list can hide valid history.
- **Exchange.** A local unit field works under the one-value agreement. To describe uncertainty, units and calibration together, consider linking to a result resource with `sosa:hasResult` and choosing an appropriate quantity vocabulary.

**Transfer exercise.** Two probes trade shelves in a refrigerator at noon. How would you compare the top shelf in the morning and afternoon?

<details>
<summary>Sketch the links before opening the answer</summary>

Identify each shelf separately. Link each observation to the relevant area, temperature property, time and probe. Filter by the top shelf to follow that location across the swap. Grouping by probe gives the history of the instrument. If only probe IDs were recorded, you need a time-indexed installation log to reconstruct the locations.

</details>

## Find the reading that disappeared from the report

~~~sh
python examples/practice.py query study/readings.ttl study/volts.rq
~~~

Find `:r2` in `study/readings.ttl`. Compute `17900 × 0.001 = 17.9`. Compared with 18.2 V for r1, the result an hour later is 0.3 V lower. Trailing decimal zeros do not change the value. Change only r2's `:millivolt` to `:mV` and rerun. One row remains. The `VALUES` table accepts only two agreed unit identifiers, so the new spelling drops out before conversion.

Save this independent check as `study/units.rq`. It lists all observations with an optional unit. The second command should show r2 and the new unit. A missing unit appears as `—`. This distinguishes a missing observation from one you cannot convert. Confirm the original unit before restoring `:millivolt` and checking for two rows again.

~~~sparql
PREFIX : <https://example.org/workshop#>
PREFIX sosa: <http://www.w3.org/ns/sosa/>
SELECT ?reading ?unit WHERE {
  ?reading a sosa:Observation .
  OPTIONAL { ?reading :unit ?unit }
}
ORDER BY ?reading
~~~

~~~sh
python examples/practice.py query study/readings.ttl study/units.rq
~~~

See the SOSA definitions of [observation](https://www.w3.org/TR/vocab-ssn/#SOSAObservation), [phenomenon time](https://www.w3.org/TR/vocab-ssn/#SOSAphenomenonTime) and [result time](https://www.w3.org/TR/vocab-ssn/#SOSAresultTime).

---

[← Previous · 10. Datatypes, annotations, and ontology versions](10-datatypes-metadata.md) · [Next · 11. Choose semantics, profiles, and tools →](11-semantics-tools.md)
