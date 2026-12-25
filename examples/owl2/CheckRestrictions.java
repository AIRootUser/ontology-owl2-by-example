import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;

import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;

/** Verify every checkbox combination in the offline exercise against the source ontology. */
class CheckRestrictions {
    private static IRI iri(String name) {
        return IRI.create("https://example.org/ontology-course/library#" + name);
    }

    private static String answer(OWLReasoner reasoner, OWLDataFactory data,
                                 OWLNamedIndividual subject, OWLClassExpression type) {
        if (reasoner.isEntailed(data.getOWLClassAssertionAxiom(type, subject))) return "Y";
        if (reasoner.isEntailed(data.getOWLClassAssertionAxiom(type.getComplementNNF(), subject))) return "N";
        return "?";
    }

    public static void main(String[] args) throws Exception {
        var directory = Path.of(args[0]);
        var manager = OWLManager.createOWLOntologyManager();
        var base = manager.loadOntologyFromOntologyDocument(directory.resolve("library.ttl").toFile());
        var data = manager.getOWLDataFactory();
        var item = data.getOWLNamedIndividual(iri("unlocatedTool"));
        var east = data.getOWLNamedIndividual(iri("eastSite"));
        var keptAt = data.getOWLObjectProperty(iri("keptAt"));
        var branch = data.getOWLClass(iri("BranchSite"));
        var only = data.getOWLObjectAllValuesFrom(keptAt, branch);
        var some = data.getOWLObjectSomeValuesFrom(keptAt, branch);
        var atEast = data.getOWLObjectHasValue(keptAt, east);
        var allSites = data.getOWLObjectAllValuesFrom(keptAt, data.getOWLClass(iri("Site")));
        OWLAxiom[] choices = {
            data.getOWLClassAssertionAxiom(only, item),
            data.getOWLClassAssertionAxiom(some, item),
            data.getOWLObjectPropertyAssertionAxiom(keptAt, item, east),
            data.getOWLClassAssertionAxiom(data.getOWLObjectMaxCardinality(0, keptAt), item)
        };
        var results = new ArrayList<String>();
        for (int mask = 0; mask < (1 << choices.length); mask++) {
            var sample = manager.createOntology(base.getAxioms());
            for (int bit = 0; bit < choices.length; bit++) {
                if ((mask & (1 << bit)) != 0) manager.addAxiom(sample, choices[bit]);
            }
            if (!new OWL2DLProfile().checkOntology(sample).isInProfile()) {
                throw new AssertionError("Outside OWL 2 DL at mask " + mask);
            }
            var reasoner = new ReasonerFactory().createReasoner(sample);
            try {
                String result = reasoner.isConsistent()
                    ? answer(reasoner, data, item, only) + answer(reasoner, data, item, some)
                    + answer(reasoner, data, item, atEast) + answer(reasoner, data, item, allSites)
                    : "X";
                results.add("\"" + result + "\"");
            } finally {
                reasoner.dispose();
                manager.removeOntology(sample);
            }
        }
        String expected = "const states = [" + String.join(",", results) + "];";
        String page = Files.readString(directory.resolve("restrictions.html"));
        if (!page.contains(expected)) throw new AssertionError("Review offline answers. Expected " + expected);
        System.out.println("PASS " + results.size() + " HermiT results match the offline lesson");
    }
}
