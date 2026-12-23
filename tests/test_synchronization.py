from services.synchronization_service import SynchronizationService

def test_socket_emission():
    # Verify method call executes without error
    SynchronizationService.notify_transaction_change(1, 'create', {'id': 1, 'amount': 100})
