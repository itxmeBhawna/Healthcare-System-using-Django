from django.contrib.auth import authenticate, get_user_model


def normalize_email(email):
    return (email or '').strip().lower()


def register_user(name, email, password):
    email = normalize_email(email)
    if get_user_model().objects.filter(email=email).exists():
        raise ValueError('A user with this email already exists.')
    return get_user_model().objects.create_user(
        email=email,
        password=password,
        name=name.strip(),
        role=get_user_model().Role.USER,
    )


def authenticate_user(email, password):
    email = normalize_email(email)
    return authenticate(username=email, password=password)
