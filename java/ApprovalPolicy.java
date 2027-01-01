/** An independent Java implementation of the demo's approval policy. */
public final class ApprovalPolicy {
    enum Action { LOOKUP_PRICE, DRAFT_MESSAGE, SEND_MESSAGE, MAKE_PAYMENT }
    enum Decision { ALLOW, DENY, INVALID }
    static Decision check(Action action, String recipient, int amount, boolean approved) {
        if (action == null) return Decision.INVALID;
        return switch (action) {
            case LOOKUP_PRICE -> Decision.ALLOW;
            case DRAFT_MESSAGE, SEND_MESSAGE, MAKE_PAYMENT -> {
                if (!"Asha".equals(recipient) && !"Ravi".equals(recipient)) yield Decision.INVALID;
                if (action == Action.MAKE_PAYMENT && (amount < 1 || amount > 500)) yield Decision.INVALID;
                if (action == Action.DRAFT_MESSAGE) yield Decision.ALLOW;
                yield approved ? Decision.ALLOW : Decision.DENY;
            }
        };
    }
    private static void test(Decision expected, Action action, String recipient, int amount, boolean approved) {
        if (check(action, recipient, amount, approved) != expected) throw new AssertionError(action);
    }
    public static void main(String[] args) {
        test(Decision.ALLOW, Action.LOOKUP_PRICE, null, 0, false);
        test(Decision.ALLOW, Action.DRAFT_MESSAGE, "Asha", 0, false);
        test(Decision.DENY, Action.SEND_MESSAGE, "Ravi", 0, false);
        test(Decision.ALLOW, Action.SEND_MESSAGE, "Ravi", 0, true);
        test(Decision.DENY, Action.MAKE_PAYMENT, "Asha", 100, false);
        test(Decision.ALLOW, Action.MAKE_PAYMENT, "Asha", 500, true);
        test(Decision.INVALID, Action.MAKE_PAYMENT, "Asha", 501, true);
        test(Decision.INVALID, Action.MAKE_PAYMENT, "Ravi", 0, true);
        test(Decision.INVALID, Action.SEND_MESSAGE, "Unknown", 0, true);
        test(Decision.INVALID, null, null, 0, true);
        System.out.println("10 Java policy checks passed");
    }
}
