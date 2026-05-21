import pytest
import threading
from websockets.exceptions import WebSocketDisconnect

def receive_with_timeout(websocket, timeout=0.5):
    result = [None]
    error = [None]
    def target():
        try:
            result[0] = websocket.receive_json()
        except Exception as e:
            error[0] = e
    thread = threading.Thread(target=target)
    thread.start()
    thread.join(timeout)
    if thread.is_alive():
        raise TimeoutError("No message received within timeout")
    if error[0]:
        raise error[0]
    return result[0]

def test_websocket_connect_valid(client):
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        data = ws.receive_json()
        assert data["type"] == "system"
        assert "joined" in data["message"]

def test_websocket_missing_username(client):
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/rooms/test?username="):
            pass

def test_websocket_whitespace_username(client):
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/rooms/test?username=%20%20"):
            pass

def test_websocket_send_message(client):
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        ws.receive_json()  # join
        ws.send_json({"type": "message", "text": "Hello"})
        resp = ws.receive_json()
        assert resp["type"] == "message"
        assert resp["text"] == "Hello"
        assert resp["username"] == "alice"

def test_two_clients_same_room(client):
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/test?username=bob") as ws2:
            ws2.receive_json()
            ws1.send_json({"type": "message", "text": "Hi bob"})
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()
            assert msg1["text"] == "Hi bob"
            assert msg2["text"] == "Hi bob"

def test_different_rooms(client):
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()
            ws1.send_json({"type": "message", "text": "secret"})
            # ws1 получает своё сообщение
            msg1 = ws1.receive_json()
            assert msg1["text"] == "secret"
            # ws2 не должно получить
            with pytest.raises(TimeoutError):
                receive_with_timeout(ws2, timeout=0.2)

def test_long_message(client):
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        ws.receive_json()
        long_text = "a" * 301
        ws.send_json({"type": "message", "text": long_text})
        error = ws.receive_json()
        assert error["type"] == "error"
        assert error["detail"] == "Message is too long"

def test_room_users_endpoint(client):
    with client.websocket_connect("/ws/rooms/testroom?username=alice") as ws:
        ws.receive_json()
        resp = client.get("/rooms/testroom/users")
        assert resp.status_code == 200
        assert resp.json() == {"room_id": "testroom", "users": ["alice"]}
    # после отключения
    resp = client.get("/rooms/testroom/users")
    assert resp.json() == {"room_id": "testroom", "users": []}