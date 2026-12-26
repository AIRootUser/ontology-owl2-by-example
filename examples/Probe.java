import java.nio.file.Path;
import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLAxiom;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;

/** Ask one positive/negative question in the full library namespace (lessons 7–15). */
class Probe {
    static IRI iri(String name) {
        return IRI.create("https://example.org/ontology-course/library#" + name);
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 4) {
            throw new IllegalArgumentException("Usage: Probe.java file.ttl subject (a|same|property) object");
        }
        var manager = OWLManager.createOWLOntologyManager();
        var model = manager.loadOntologyFromOntologyDocument(Path.of(args[0]).toFile());
        var profile = new OWL2DLProfile().checkOntology(model);
        if (!profile.isInProfile()) {
            throw new IllegalArgumentException(profile.toString());
        }
        var data = manager.getOWLDataFactory();
        var subject = data.getOWLNamedIndividual(iri(args[1]));
        var target = iri(args[3]);
        var object = data.getOWLNamedIndividual(target);
        var type = data.getOWLClass(target);
        var property = data.getOWLObjectProperty(iri(args[2]));
        boolean known = model.containsIndividualInSignature(subject.getIRI())
                && (args[2].equals("a") ? model.containsClassInSignature(target)
                    : model.containsIndividualInSignature(target)
                      && (args[2].equals("same") || model.containsObjectPropertyInSignature(property.getIRI())));
        if (!known) {
            throw new IllegalArgumentException("Check spelling, case and namespace / 请核对拼写、大小写和命名空间");
        }

        OWLAxiom yes, no;
        switch (args[2]) {
            case "a" -> {
                yes = data.getOWLClassAssertionAxiom(type, subject);
                no = data.getOWLClassAssertionAxiom(type.getComplementNNF(), subject);
            }
            case "same" -> {
                yes = data.getOWLSameIndividualAxiom(subject, object);
                no = data.getOWLDifferentIndividualsAxiom(subject, object);
            }
            default -> {
                yes = data.getOWLObjectPropertyAssertionAxiom(property, subject, object);
                no = data.getOWLNegativeObjectPropertyAssertionAxiom(property, subject, object);
            }
        }
        var reasoner = new ReasonerFactory().createReasoner(model);
        try {
            if (!reasoner.isConsistent()) {
                throw new IllegalStateException("INCONSISTENT / 本体不一致");
            } else if (reasoner.isEntailed(yes)) {
                System.out.println("YES / 可推出");
            } else if (reasoner.isEntailed(no)) {
                System.out.println("NO / 可推出否定");
            } else {
                System.out.println("UNKNOWN / 正反都推不出");
            }
        } finally {
            reasoner.dispose();
        }
    }
}
