import hashlib



def get_hash(transaction_data, secret_key):
    # signature должна формироваться через SHA256 хеш, для строки состоящей из конкатенации значений объекта
    # в алфавитном порядке ключей и “секретного ключа” хранящегося в конфигурации
    # проекта ({account_id}{amount}{transaction_id}{user_id}{secret_key}).
    text = ''.join(
        [
            str(transaction_data[i])
            for i in ['account_id', 'amount', 'transaction_id', 'user_id']
        ]
    )
    text += str(secret_key)

    byte_data = text.encode('utf-8')
    hash_object = hashlib.sha256(byte_data)
    return hash_object.hexdigest()
