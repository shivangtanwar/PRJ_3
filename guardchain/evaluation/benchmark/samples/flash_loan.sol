// SPDX-License-Identifier: MIT
// SWC-107: Reentrancy in flash loan callback
pragma solidity ^0.8.0;

/**
 * @title FlashLoan
 * @notice A flash loan pool vulnerable to reentrancy.
 *         The executeFlashLoan function calls the borrower's
 *         callback before verifying the loan is repaid, allowing
 *         the borrower to re-enter and drain the pool.
 */
contract FlashLoan {
    mapping(address => uint256) public balances;
    uint256 public poolBalance;

    event Deposit(address indexed depositor, uint256 amount);
    event FlashLoanExecuted(address indexed borrower, uint256 amount, uint256 fee);

    function deposit() external payable {
        balances[msg.sender] += msg.value;
        poolBalance += msg.value;
        emit Deposit(msg.sender, msg.value);
    }

    // VULNERABLE: Callback before repayment check (SWC-107)
    function executeFlashLoan(uint256 amount) external {
        require(amount <= poolBalance, "Insufficient pool");

        uint256 balanceBefore = address(this).balance;
        uint256 fee = (amount * 9) / 10000; // 0.09% fee

        // Send loan to borrower — external call before state check (SWC-107)
        (bool sent, ) = msg.sender.call{value: amount}(  // Line 33: reentrancy
            abi.encodeWithSignature("onFlashLoan(uint256,uint256)", amount, fee)
        );
        require(sent, "Loan transfer failed");

        // Repayment check — but borrower already has the funds and can re-enter
        require(
            address(this).balance >= balanceBefore + fee,
            "Flash loan not repaid"
        );

        poolBalance = address(this).balance;
        emit FlashLoanExecuted(msg.sender, amount, fee);
    }

    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        balances[msg.sender] -= amount;
        poolBalance -= amount;
        payable(msg.sender).transfer(amount);
    }

    receive() external payable {}
}
