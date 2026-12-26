# 8.1. Combine classes to select tools

[简体中文](../../zh-CN/book/08-class-expressions.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-1"></a>

A repair technician wants to pack only items known to be non-powered tools. The wrench is a Hand Tool. A second item, `unlocatedTool`, is known only to be a Tool. Neither has an explicit non-powered label. Which can you pack?

## Check two conditions

Use the [full example](../../../examples/owl2/library.ttl). A NonPowerTool must be a Tool and provably outside PowerTool. Follow the evidence in each arrow.

```mermaid
flowchart LR
    w["Wrench"] -->|instance of| h["HandTool"]
    h -->|subclass of| t["Tool"]
    h -->|disjoint with| p["PowerTool"]
    u["Unspecified tool"] -->|instance of| t
```

The subclass axiom gets the wrench through the first test. Disjointness gives the second. The other item passes just the first. It could still be a drill, so leave it out of the box.

## Intersection, union and complement

Read `and` as passing both tests, `or` as passing at least one, and `not` as taking the complement. The next lesson unpacks the storage condition in the first row.

| Manchester expression | Set reading | What to watch for |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | Intersection, both conditions | You need evidence of Tool membership as well as the restricted relation |
| `PowerTool or HandTool` | Union, membership in at least one | Both memberships would be allowed if the two classes were not disjoint |
| `Tool and (not PowerTool)` | The tools outside Power Tool | Missing power information does not put an item here |

In Turtle these constructors are `owl:intersectionOf`, `owl:unionOf` and `owl:complementOf`.

<a name="task-08-a"></a>

**Try it · 08-A**　Remove disjointness between HandTool and PowerTool. Is the wrench still safe to pack?

<details>
<summary>Show a hint</summary>

Imagine a device with both a crank and a motor.

</details>

<details>
<summary>Check your reasoning</summary>

Unknown. A hand tool is still a tool, but it could also be powered. The evidence excluding power has disappeared.

</details>

## Produce all three answers in a copy

Use the [Chapter 7 probe](07-core-owl.md#probe). Keep the original text and restore `study/library.ttl` after each experiment. All three questions use one class. Make two evidence columns for each item, “is a Tool” and “can rule out PowerTool.”

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl wrench a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a NonPowerTool
~~~

Expect YES for the wrench, NO for the drill and UNKNOWN for the unclassified tool. The drill is already a PowerTool, which excludes it from the complement. The unclassified tool can fall on either side. Append **only** this statement and repeat the last command.

~~~turtle
lib:unlocatedTool a lib:HandTool .
~~~

It becomes YES. Replace the added `HandTool` with `PowerTool` to get NO. Keeping both lines violates disjointness. Remove the experimental line. What if you dropped `Tool` from the definition? Even sites, known to be disjoint from tools, would qualify as “non-powered.” The intersection sets the scope.

[Primer §5.1](https://www.w3.org/TR/owl2-primer/#Complex_Classes)

---

[← Previous · 7. Write your first OWL axioms](07-core-owl.md) · [Next · 8.2. Only branch sites or at least one branch site? →](08b-restrictions.md)
