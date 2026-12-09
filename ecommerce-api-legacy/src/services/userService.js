class UserService {
    constructor({ db, userModel, enrollmentModel, paymentModel, logger }) {
        this.db = db;
        this.userModel = userModel;
        this.enrollmentModel = enrollmentModel;
        this.paymentModel = paymentModel;
        this.logger = logger;
    }

    // Remove o usuário e seus dependentes na mesma transação (sem órfãos).
    deleteUser(userId) {
        return this.db.transaction(async (tx) => {
            await this.paymentModel.deleteByUserId(userId, tx);
            await this.enrollmentModel.deleteByUserId(userId, tx);
            await this.userModel.deleteById(userId, tx);
            this.logger.info('Usuário removido', { userId });
        });
    }
}

module.exports = UserService;
