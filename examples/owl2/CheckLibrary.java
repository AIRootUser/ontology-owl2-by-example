import java.nio.file.Path;
import java.util.Set;

import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLClassExpression;
import org.semanticweb.owlapi.model.OWLDataFactory;
import org.semanticweb.owlapi.model.OWLNamedIndividual;
import org.semanticweb.owlapi.model.OWLObjectProperty;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;

class CheckLibrary {
    private static final String NAMESPACE = "https://example.org/ontology-course/library#";

    private static IRI iri(String localName) {
        return IRI.create(NAMESPACE + localName);
    }

    private static void check(String description, boolean actual) {
        if (!actual) {
            throw new AssertionError(description);
        }
        System.out.println("PASS " + description);
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            throw new IllegalArgumentException("Usage: CheckLibrary.java <ontology.ttl>");
        }
        var manager = OWLManager.createOWLOntologyManager();
        var ontology = manager.loadOntologyFromOntologyDocument(Path.of(args[0]).toFile());
        var profile = new OWL2DLProfile().checkOntology(ontology);
        check("OWL 2 DL profile: " + profile.getViolations().size() + " violations", profile.isInProfile());

        OWLDataFactory data = manager.getOWLDataFactory();
        OWLNamedIndividual drill = data.getOWLNamedIndividual(iri("drill"));
        OWLNamedIndividual repairDrill = data.getOWLNamedIndividual(iri("drillFromRepair"));
        OWLNamedIndividual wrench = data.getOWLNamedIndividual(iri("wrench"));
        OWLNamedIndividual unlocated = data.getOWLNamedIndividual(iri("unlocatedTool"));
        OWLNamedIndividual east = data.getOWLNamedIndividual(iri("eastSite"));
        OWLNamedIndividual west = data.getOWLNamedIndividual(iri("westSite"));
        OWLNamedIndividual loan17 = data.getOWLNamedIndividual(iri("loan17"));
        OWLNamedIndividual loan18 = data.getOWLNamedIndividual(iri("loan18"));
        OWLNamedIndividual futureLoan = data.getOWLNamedIndividual(iri("futureLoan"));
        OWLObjectProperty keptAt = data.getOWLObjectProperty(iri("keptAt"));
        OWLObjectProperty forTool = data.getOWLObjectProperty(iri("forTool"));
        OWLClassExpression tool = data.getOWLClass(iri("Tool"));
        OWLClassExpression stored = data.getOWLClass(iri("StoredTool"));
        OWLClassExpression shortLoan = data.getOWLClass(iri("ShortLoan"));
        OWLClassExpression branchSite = data.getOWLClass(iri("BranchSite"));

        OWLReasoner reasoner = new ReasonerFactory().createReasoner(ontology);
        try {
            check("Base ontology is consistent", reasoner.isConsistent());
            check("Subclass membership", reasoner.isEntailed(data.getOWLClassAssertionAxiom(tool, drill)));
            check("Classified by a definition",
                    reasoner.isEntailed(data.getOWLClassAssertionAxiom(stored, drill)));
            check("Missing site leaves stored status unknown",
                    !reasoner.isEntailed(data.getOWLClassAssertionAxiom(stored, unlocated))
                    && !reasoner.isEntailed(data.getOWLClassAssertionAxiom(stored.getComplementNNF(), unlocated)));
            check("Disjointness supports a complement",
                    reasoner.isEntailed(data.getOWLClassAssertionAxiom(
                            data.getOWLClass(iri("NonPowerTool")), wrench)));
            check("Enumeration entails state membership",
                    reasoner.isEntailed(data.getOWLClassAssertionAxiom(
                            data.getOWLClass(iri("InventoryState")), data.getOWLNamedIndividual(iri("onShelf")))));
            check("Inverse property reverses direction",
                    reasoner.isEntailed(data.getOWLObjectPropertyAssertionAxiom(
                            data.getOWLObjectProperty(iri("stores")), east, drill)));
            check("Property chain follows two links",
                    reasoner.isEntailed(data.getOWLObjectPropertyAssertionAxiom(
                            data.getOWLObjectProperty(iri("coversTool")), data.getOWLNamedIndividual(iri("jo")), drill)));
            check("Symmetric relation reverses direction",
                    reasoner.isEntailed(data.getOWLObjectPropertyAssertionAxiom(
                            data.getOWLObjectProperty(iri("adjacentTo")), west, east)));
            check("Transitive relation takes a shortcut",
                    reasoner.isEntailed(data.getOWLObjectPropertyAssertionAxiom(
                            data.getOWLObjectProperty(iri("partOfRegion")),
                            data.getOWLNamedIndividual(iri("district")), data.getOWLNamedIndividual(iri("metro")))));
            check("Keys use both fields to identify the two drill names",
                    reasoner.isEntailed(data.getOWLSameIndividualAxiom(drill, repairDrill))
                    && !reasoner.isEntailed(data.getOWLSameIndividualAxiom(drill, wrench)));
            check("Exact cardinality requires an existing filler without naming the drill",
                    reasoner.isEntailed(data.getOWLClassAssertionAxiom(
                            data.getOWLObjectSomeValuesFrom(forTool, tool), futureLoan))
                    && !reasoner.isEntailed(data.getOWLObjectPropertyAssertionAxiom(forTool, futureLoan, drill)));
            check("One visible loan item does not establish an upper bound",
                    !reasoner.isEntailed(data.getOWLClassAssertionAxiom(
                            data.getOWLClass(iri("SingleToolLoan")), loan17)));
            check("Datatype interval classifies 12 hours and leaves loan 18 undecided",
                    reasoner.isEntailed(data.getOWLClassAssertionAxiom(shortLoan, loan17))
                    && !reasoner.isEntailed(data.getOWLClassAssertionAxiom(shortLoan, loan18))
                    && !reasoner.isEntailed(data.getOWLClassAssertionAxiom(shortLoan.getComplementNNF(), loan18)));
        } finally {
            reasoner.dispose();
        }

        var universal = data.getOWLClassAssertionAxiom(
                data.getOWLObjectAllValuesFrom(keptAt, branchSite), unlocated);
        var onlyOntology = manager.createOntology(Set.of(universal));
        OWLReasoner onlyReasoner = new ReasonerFactory().createReasoner(onlyOntology);
        try {
            check("A universal restriction can hold with zero fillers",
                    !onlyReasoner.isEntailed(data.getOWLClassAssertionAxiom(
                            data.getOWLObjectSomeValuesFrom(keptAt, branchSite), unlocated)));
        } finally {
            onlyReasoner.dispose();
        }

        var collision = data.getOWLObjectPropertyAssertionAxiom(
                data.getOWLObjectProperty(iri("normallyKeptAt")), drill, west);
        var conflict = manager.createOntology(ontology.getAxioms());
        manager.addAxiom(conflict, collision);
        OWLReasoner conflictReasoner = new ReasonerFactory().createReasoner(conflict);
        try {
            check("Two known distinct sites contradict a functional property assertion",
                    !conflictReasoner.isConsistent());
        } finally {
            conflictReasoner.dispose();
        }
    }
}
