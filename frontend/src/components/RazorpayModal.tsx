import React, { useState } from 'react';
import { 
  CreditCard, 
  CheckCircle2, 
  Smartphone, 
  Building, 
  QrCode, 
  Lock,
  X
} from 'lucide-react';

interface RazorpayModalProps {
  amount: number;
  description: string;
  onSuccess: () => void;
  onCancel: () => void;
}

export const RazorpayModal: React.FC<RazorpayModalProps> = ({
  amount,
  description,
  onSuccess,
  onCancel,
}) => {
  const [method, setMethod] = useState<'upi' | 'card' | 'netbanking'>('upi');
  const [upiId, setUpiId] = useState('ciso-auth@okhdfcbank');
  const [cardNumber, setCardNumber] = useState('4242 •••• •••• 4242');
  const [selectedBank, setSelectedBank] = useState('HDFC Bank');
  const [isProcessing, setIsProcessing] = useState(false);
  const [paymentSuccess, setPaymentSuccess] = useState(false);

  const handlePay = () => {
    setIsProcessing(true);
    setTimeout(() => {
      setIsProcessing(false);
      setPaymentSuccess(true);
      setTimeout(() => {
        onSuccess();
      }, 1600);
    }, 1100);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="relative w-full max-w-md bg-[#ffffff] dark:bg-[#16171b] border border-[#ded9cc] dark:border-white/[0.12] rounded-md p-6 shadow-elevated space-y-5 text-[#18191c] dark:text-[#edebe6]">
        
        {/* Razorpay Brand Header */}
        <div className="flex items-center justify-between pb-3 border-b border-[#ded9cc] dark:border-white/[0.08]">
          <div className="flex items-center gap-2">
            <div className="px-2 py-0.5 rounded-sm bg-[#0c2340] dark:bg-[#1e3a5f] text-white font-mono font-bold text-[11px] tracking-wider border border-[#1e3a5f]">
              Razorpay
            </div>
            <span className="text-[11px] font-mono text-[#737067] dark:text-[#888d9c]">SECURE CHECKOUT</span>
          </div>

          <div className="text-right">
            <span className="text-[10px] font-mono text-[#8a867c] dark:text-[#7f8493] block uppercase">Total Payable</span>
            <span className="text-base font-bold font-mono text-petrol-700 dark:text-petrol-400">
              ₹{amount.toLocaleString()} INR
            </span>
          </div>
        </div>

        {paymentSuccess ? (
          <div className="py-8 text-center space-y-3">
            <div className="w-12 h-12 rounded-sm bg-sage-50 dark:bg-sage-950/60 text-sage-600 dark:text-sage-400 flex items-center justify-center mx-auto border border-sage-300 dark:border-sage-800">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <h3 className="text-base font-bold">Settlement Authorized via Razorpay</h3>
            <p className="text-xs text-[#636773] dark:text-[#8f94a3] max-w-xs mx-auto font-mono">
              Transaction token generated. Simulation dispatch queued for target cohort.
            </p>
          </div>
        ) : (
          <>
            {/* Scope Summary */}
            <div className="p-3 rounded-sm bg-[#edebe4]/60 dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.08] text-xs space-y-0.5">
              <span className="text-[10px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Authorized Assessment</span>
              <p className="font-medium text-[#18191c] dark:text-[#edebe6]">{description}</p>
            </div>

            {/* Payment Method Tabs matching Wireframe: UPI, Cards, Netbanking */}
            <div className="grid grid-cols-3 gap-2">
              <button
                type="button"
                onClick={() => setMethod('upi')}
                className={`py-2 px-3 rounded-sm text-xs font-semibold border transition-all flex flex-col items-center gap-1 active:scale-[0.98] cursor-pointer ${
                  method === 'upi'
                    ? 'bg-[#edebe4] dark:bg-[#20232b] border-[#ded9cc] dark:border-white/[0.2] text-[#18191c] dark:text-[#edebe6]'
                    : 'bg-[#ffffff] dark:bg-[#121317] border-[#ded9cc] dark:border-white/[0.06] text-[#737067] dark:text-[#888d9c]'
                }`}
              >
                <Smartphone className="w-3.5 h-3.5" />
                <span>UPI</span>
              </button>

              <button
                type="button"
                onClick={() => setMethod('card')}
                className={`py-2 px-3 rounded-sm text-xs font-semibold border transition-all flex flex-col items-center gap-1 active:scale-[0.98] cursor-pointer ${
                  method === 'card'
                    ? 'bg-[#edebe4] dark:bg-[#20232b] border-[#ded9cc] dark:border-white/[0.2] text-[#18191c] dark:text-[#edebe6]'
                    : 'bg-[#ffffff] dark:bg-[#121317] border-[#ded9cc] dark:border-white/[0.06] text-[#737067] dark:text-[#888d9c]'
                }`}
              >
                <CreditCard className="w-3.5 h-3.5" />
                <span>Card</span>
              </button>

              <button
                type="button"
                onClick={() => setMethod('netbanking')}
                className={`py-2 px-3 rounded-sm text-xs font-semibold border transition-all flex flex-col items-center gap-1 active:scale-[0.98] cursor-pointer ${
                  method === 'netbanking'
                    ? 'bg-[#edebe4] dark:bg-[#20232b] border-[#ded9cc] dark:border-white/[0.2] text-[#18191c] dark:text-[#edebe6]'
                    : 'bg-[#ffffff] dark:bg-[#121317] border-[#ded9cc] dark:border-white/[0.06] text-[#737067] dark:text-[#888d9c]'
                }`}
              >
                <Building className="w-3.5 h-3.5" />
                <span>Netbanking</span>
              </button>
            </div>

            {/* Tab Inputs */}
            <div className="p-3.5 rounded-sm bg-[#edebe4]/40 dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.08] space-y-3 text-xs">
              {method === 'upi' && (
                <div className="space-y-1.5">
                  <label className="block text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Virtual Payment Address (VPA)</label>
                  <input
                    type="text"
                    value={upiId}
                    onChange={(e) => setUpiId(e.target.value)}
                    className="w-full bg-[#ffffff] dark:bg-[#18191e] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6] font-mono text-xs"
                  />
                  <div className="flex items-center gap-1.5 pt-1 text-[11px] text-[#737067] dark:text-[#888d9c]">
                    <QrCode className="w-3.5 h-3.5 text-petrol-600" />
                    <span>Instant authorization via GPay, PhonePe, or BHIM</span>
                  </div>
                </div>
              )}

              {method === 'card' && (
                <div className="space-y-2">
                  <label className="block text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Card Details</label>
                  <input
                    type="text"
                    value={cardNumber}
                    onChange={(e) => setCardNumber(e.target.value)}
                    className="w-full bg-[#ffffff] dark:bg-[#18191e] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6] font-mono text-xs"
                  />
                  <div className="grid grid-cols-2 gap-2 pt-0.5">
                    <input
                      type="text"
                      placeholder="MM/YY"
                      defaultValue="12/28"
                      className="bg-[#ffffff] dark:bg-[#18191e] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6] font-mono text-xs"
                    />
                    <input
                      type="password"
                      placeholder="CVV"
                      defaultValue="•••"
                      className="bg-[#ffffff] dark:bg-[#18191e] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6] font-mono text-xs"
                    />
                  </div>
                </div>
              )}

              {method === 'netbanking' && (
                <div className="space-y-1.5">
                  <label className="block text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Corporate Banking Partner</label>
                  <select
                    value={selectedBank}
                    onChange={(e) => setSelectedBank(e.target.value)}
                    className="w-full bg-[#ffffff] dark:bg-[#18191e] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6] text-xs"
                  >
                    <option value="HDFC Bank">HDFC Bank Corporate</option>
                    <option value="State Bank of India">State Bank of India (SBI)</option>
                    <option value="ICICI Bank">ICICI Corporate Banking</option>
                    <option value="Axis Bank">Axis Bank Ltd.</option>
                    <option value="Kotak Mahindra Bank">Kotak Mahindra Bank</option>
                  </select>
                </div>
              )}
            </div>

            {/* Actions */}
            <div className="flex items-center justify-between gap-3 pt-2">
              <button
                type="button"
                onClick={onCancel}
                className="px-3.5 py-2 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] border border-[#ded9cc] dark:border-white/[0.1] text-[#636773] dark:text-[#8f94a3] text-xs font-semibold active:scale-[0.98] transition-all"
              >
                Cancel
              </button>

              <button
                type="button"
                onClick={handlePay}
                disabled={isProcessing}
                className="flex-1 px-4 py-2 rounded-sm bg-petrol-700 dark:bg-petrol-600 hover:bg-petrol-800 dark:hover:bg-petrol-500 text-white font-bold text-xs shadow-micro border border-petrol-800 dark:border-petrol-400 flex items-center justify-center gap-1.5 cursor-pointer active:scale-[0.98] transition-all"
              >
                {isProcessing ? (
                  <span className="font-mono">Verifying via Razorpay...</span>
                ) : (
                  <>
                    <Lock className="w-3.5 h-3.5" />
                    <span>Authorize ₹{amount.toLocaleString()}</span>
                  </>
                )}
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
};
