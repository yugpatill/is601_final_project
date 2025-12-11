def test_profile_update_and_password_change(client_with_user):
    client, user = client_with_user

    # 1. Update profile
    update = client.post("/profile/update", json={
        "first_name": "NewName",
        "last_name": "Last"
    })
    assert update.status_code == 200

    # 2. Change password
    pwd = client.post("/profile/change-password", json={
        "current_password": "InitialPass123!",
        "new_password": "NewPass456!",
        "confirm_new_password": "NewPass456!"
    })
    assert pwd.status_code == 200

    # 3. Login with NEW password must work
    login_ok = client.post("/auth/login", json={
        "username": "profileuser",
        "password": "NewPass456!"
    })
    assert login_ok.status_code == 200

    # 4. Login with OLD password must fail
    login_fail = client.post("/auth/login", json={
        "username": "profileuser",
        "password": "InitialPass123!"
    })
    assert login_fail.status_code == 401