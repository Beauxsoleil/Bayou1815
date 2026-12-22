#include "BayouGuide.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace {
double Ground(FVector P) {
    const double X=P.X*.01, Y=P.Y*.01;
    const double D=FMath::Abs(Y-5*sin(.052*X)-3*sin(.113*X))-8.6-1.51*cos(.143*X);
    return 100*(FMath::Clamp(D*.32,-1.32,1.13)+.065*sin(X*.74+Y*.91)+.047*sin(2*X-1.1*Y)+.035*sin(.4*X+3*Y));
}
bool Dock(FVector P,double Extra=0) {
    return FMath::Abs(P.X-3100)<94+Extra && P.Y>-929-Extra && P.Y<62+Extra;
}
double FloorAt(FVector P) {
    if(Dock(P)) return 162-FMath::Clamp((P.Y+917)*.152,0.,72.);
    if(FMath::Abs(P.X-3100)<410 && P.Y>-1090 && P.Y<-929) return 164;
    return Ground(P);
}
bool Cabin(FVector P) {
    return FMath::Abs(P.X-3100)<420 && P.Y>-1720 && P.Y<-1050;
}
const FQuat Facing=FRotator(0,180,0).Quaternion();
UStaticMesh* Asset(FString Name) {
    return LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Bayou/Models/%s.%s"),*Name,*Name));
}
}
ABayouMode::ABayouMode() {
    DefaultPawnClass=ABayouGuide::StaticClass();
    HUDClass=ABayouHUD::StaticClass();
}
ABayouGuide::ABayouGuide() {
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Guide")));
    Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("View"));
    Camera->SetupAttachment(RootComponent);
    Camera->SetFieldOfView(72);
    auto& Grade=Camera->PostProcessSettings;
    Grade.bOverride_AutoExposureMinBrightness=true;
    Grade.bOverride_AutoExposureMaxBrightness=true;
    Grade.AutoExposureMinBrightness=.8;
    Grade.AutoExposureMaxBrightness=.8;
    Grade.bOverride_AutoExposureBias=true;
    Grade.AutoExposureBias=.25;
    Grade.bOverride_VignetteIntensity=true;
    Grade.VignetteIntensity=.42;
    Grade.bOverride_ColorContrast=true;
    Grade.ColorContrast=FVector4(1,1,1,1.1);
}
void ABayouGuide::BeginPlay() {
    Super::BeginPlay();
    const TCHAR* Names[]={TEXT("Pirogue"),TEXT("Paddle"),TEXT("Coat"),TEXT("Head"),TEXT("BreechesL"),TEXT("BreechesR"),TEXT("BootL"),TEXT("BootR"),TEXT("SleeveL"),TEXT("SleeveR"),TEXT("CuffL"),TEXT("CuffR"),TEXT("Heron00"),TEXT("Thwart")};
    for(auto Name:Names) {
        auto* Part=NewObject<UStaticMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetStaticMesh(Asset(Name));
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->RegisterComponent();
        Pieces.Add(Part);
    }
    Pieces[13]->AttachToComponent(Pieces[0],FAttachmentTransformRules::SnapToTargetIncludingScale);
    for(int i=0;i<8;++i) Poses.Add(Asset(FString::Printf(TEXT("Heron%02d"),i)));
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It) {
        if(It->GetStaticMeshComponent()->GetStaticMesh()==nullptr) continue;
        auto* Mesh=It->GetStaticMeshComponent();
        if(Mesh->GetMaterial(0) && Mesh->GetMaterial(0)->GetName()==TEXT("M_Ripples")) Water=Mesh->CreateDynamicMaterialInstance(0);
        if(It->GetStaticMeshComponent()->GetStaticMesh()->GetName().StartsWith(TEXT("Cypress"))) Trunks.Add(It->GetActorLocation());
    }
    BoatAngle=18;
    Switch(Mode::Pirogue,Boat);
    Pose(0);
}
void ABayouGuide::Switch(Mode Next,FVector Where) {
    State=Next;
    Speed=0;
    Look=0;
    Tilt=Next==Mode::Flight?-17:-6;
    if(Next==Mode::Pirogue) Course=BoatAngle;
    SetActorLocationAndRotation(Where,FRotator(0,Course,0));
}
FVector ABayouGuide::Landing() const {
    const FVector Here=GetActorLocation();
    for(int Radius=0;Radius<=550;Radius+=25) {
        for(int i=0;i<36;++i) {
            FVector P=Here+FRotator(0,Course+i*10,0).Vector()*Radius;
            P.Z=FloorAt(P);
            if(P.Z<7 || Cabin(P) || Trunks.ContainsByPredicate([&](FVector T){return FVector::Dist2D(T,P)<68;})) continue;
            return P;
        }
    }
    return Here;
}
void ABayouGuide::Control(FKey K) {
    if(K==EKeys::H) HiddenUI=!HiddenUI;
    if(K==EKeys::V) FirstPerson=!FirstPerson;
    if(K==EKeys::B || (K==EKeys::E && State==Mode::Walking && FVector::Dist2D(GetActorLocation(),Boat)<610)) Switch(Mode::Pirogue,Boat);
    else if(K==EKeys::F && State!=Mode::Flight) Switch(Mode::Flight,GetActorLocation()+FVector(0,0,345));
    else if((K==EKeys::E && State==Mode::Pirogue) || (K==EKeys::F && State==Mode::Flight)) {
        auto P=Landing();
        if(!P.Equals(GetActorLocation())) Switch(Mode::Walking,P);
        else if(State==Mode::Flight) Switch(Mode::Pirogue,Boat);
    }
}
void ABayouGuide::Tick(float Dt) {
    Super::Tick(Dt);
    auto* PC=Cast<APlayerController>(GetController());
    if(!PC) return;
    Dt=FMath::Min(.06f,Dt);
    Clock+=Dt;
    for(auto K:{EKeys::F,EKeys::E,EKeys::V,EKeys::H,EKeys::B}) if(PC->WasInputKeyJustPressed(K)) Control(K);
    auto Down=[PC](FKey K){return PC->IsInputKeyDown(K)?1.f:0.f;};
    float DX,DY;
    PC->GetInputMouseDelta(DX,DY);
    if(Clock<.32f || FMath::Abs(DX)>220 || FMath::Abs(DY)>220) {DX=0;DY=0;}
    Look=FMath::UnwindDegrees(Look+DX*.21f);
    Tilt=FMath::Clamp(Tilt+DY*.18f,-74.f,49.f);
    if(PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) Zoom=FMath::Max(.58f,Zoom-.1f);
    if(PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) Zoom=FMath::Min(1.65f,Zoom+.1f);
    if(Down(EKeys::R)) { Look=0;Tilt=-10;Zoom=1; }
    bool Fly=State==Mode::Flight, Row=State==Mode::Pirogue;
    const float Turn=Down(EKeys::D)-Down(EKeys::A);
    Course=FMath::UnwindDegrees(Course+Turn*Dt*(Fly?78:Row?54:119));
    float Target=(Down(EKeys::W)-Down(EKeys::S))*(Fly?1620:Row?460:Down(EKeys::LeftShift)?540:246);
    Speed=FMath::FInterpTo(Speed,Target,Dt,Row?1.4f:5.f);
    Cycle+=Dt*(Row?.6+FMath::Abs(Speed)*.009:Fly?6.8:FMath::Abs(Speed)*.036);
    auto P=GetActorLocation();
    FRotator CourseRot(0,Course,0);
    auto Q=P+CourseRot.Vector()*(Speed*Dt);
    Q.X=FMath::Clamp(Q.X,-2200.,11200.);
    Q.Y=FMath::Clamp(Q.Y,-4000.,4000.);
    if(Fly) Q.Z=FMath::Clamp(Q.Z+Dt*640*(Down(EKeys::SpaceBar)-Down(EKeys::LeftShift)),FMath::Max(110.,FloorAt(Q)+110),2650.);
    else if(Row) {
        auto Dir=CourseRot.Vector()*164;
        if(Ground(Q)>-18 || Ground(Q+Dir)>-3 || Ground(Q-Dir)>-3 || Dock(Q,44) || Dock(Q+Dir,35) || Dock(Q-Dir,35)) Q=P;
        Boat=Q; BoatAngle=Course;
    } else {
        if(FloorAt(Q)<-4 || Cabin(Q) || Trunks.ContainsByPredicate([&](FVector T){return FVector::Dist2D(T,Q)<57;})) Q=P;
        Q.Z=FloorAt(Q);
    }
    SetActorLocationAndRotation(Q,CourseRot);
#if !UE_BUILD_SHIPPING
    if(FParse::Param(FCommandLine::Get(),TEXT("BayouAudit"))) {
        ++Check;
        if(Check==1) HiddenUI=true;
        if(Check==80) { Course=-90;Switch(Mode::Walking,FVector(3100,-265,90)); }
        if(Check==124) { Control(EKeys::B);Control(EKeys::F);SetActorLocation(FVector(0,0,1290)); }
        if(Check==65 || Check==115 || Check==160) {
            const FString File=FPaths::ProjectDir()/TEXT("Saved")/(Check==65?TEXT("BayouDawn.png"):Check==115?TEXT("Landing.png"):TEXT("Flight.png"));
            FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(File),false,false);
        }
        auto Send=[&](FKey Key,EInputEvent Kind){
            PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,Kind,FPlatformTime::Cycles64()));
        };
        if(Check==170) {Control(EKeys::B);Send(EKeys::W,IE_Pressed);}
        if(Check==200) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK movement %.1f cm"),Boat.Size2D());
            Send(EKeys::W,IE_Released);
            Boat=FVector(3100,360,0); BoatAngle=-90;
            Switch(Mode::Pirogue,Boat);
            Send(EKeys::E,IE_Pressed);
        }
        if(Check==207) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK dock %d"),State==Mode::Walking && Dock(GetActorLocation()));
            Send(EKeys::E,IE_Released);
            Send(EKeys::F,IE_Pressed);
        }
        if(Check==215) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK fly %d"),State==Mode::Flight);
            Send(EKeys::F,IE_Released); Send(EKeys::B,IE_Pressed);
        }
        if(Check==224) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK board %d"),State==Mode::Pirogue);
            Send(EKeys::B,IE_Released);
            FPlatformMisc::RequestExit(false);
        }

    }
#endif
    Pose(Dt);
}
void ABayouGuide::Pose(float Dt) {
    const bool Row=State==Mode::Pirogue, Fly=State==Mode::Flight;
    const double S=sin(Cycle),C=cos(Cycle),Bob=1.6*sin(Clock*1.7);
    if(Water) {
        Water->SetVectorParameterValue(TEXT("Pirogue"), FLinearColor(Boat.X*.01,Boat.Y*.01,FMath::DegreesToRadians(BoatAngle),1));
        Water->SetScalarParameterValue(TEXT("Speed"),Row?FMath::Abs(Speed)/460.f:0);
    }
    Pieces[0]->SetWorldLocationAndRotation(Boat+FVector(0,0,-7+Bob),FRotator(.46*sin(Clock),BoatAngle+180,1.25*S));
    for(int i=1;i<13;++i) Pieces[i]->SetVisibility(i==12?Fly&&!FirstPerson:!Fly&&(i==1?Row:!FirstPerson));
    auto Put=[&](int i,FVector P,FQuat R){Pieces[i]->SetRelativeLocationAndRotation(P,R*Facing);};
    if(Fly) {
        Pieces[12]->SetStaticMesh(Poses[FMath::FloorToInt(Cycle*8/(2*PI))%8]);
        Put(12,FVector(0,0,4*S),FRotator(2*C,0,0).Quaternion());
    } else {
        const double Swing=Row?S:S*FMath::Min(1.f,FMath::Abs(Speed)/180);
        const FVector Hip(Row?-22:0,0,Row?30+Bob:89+3*Swing*Swing);
        FQuat Body=FRotator(Row?-7-3*S:-3,Row?9*S:4*Swing,0).Quaternion();
        Put(2,Hip,Body);
        Put(3,Hip+Body.RotateVector(FVector(0,0,62.2)),FRotator(1.2*sin(Clock),FMath::Clamp(Look*.48f,-51.f,51.f),0).Quaternion());
        FVector Shaft=FVector(.34*S,-.56,.84).GetSafeNormal(), Centre(8+22*S,42,43+9*C+Bob);
        Put(1,Centre,Shaft.Rotation().Quaternion());
        for(int i=0;i<2;++i) {
            int Side=i*2-1;
            auto H=Hip+FVector(0,9.6*Side,0);
            auto Thigh=FRotator(Row?98:28*Side*Swing,0,0).Quaternion();
            Put(4+i,H,Thigh);
            Put(6+i,H+Thigh.RotateVector(FVector(0,0,-43)),FRotator(Row?50:28*Side*Swing-33*FMath::Max(0.,-Side*Swing),0,0).Quaternion());
            auto Shoulder=Hip+Body.RotateVector(FVector(0,21.3*Side,47));
            auto Arm=FRotator(-24*Swing*Side,0,-Side*6).Quaternion();
            auto Wrist=FRotator(12-24*Swing*Side,0,-Side*4).Quaternion();
            if(Row) {
                FVector Aim=Centre+Shaft*(i?10.5:77)-Shoulder;
                const double L=FMath::Clamp(Aim.Size(),10.,62.3);
                Aim.Normalize();
                FVector Bias(-.5,.65*Side,-1);
                Bias=(Bias-Aim*FVector::DotProduct(Aim,Bias)).GetSafeNormal();
                const double A=(29.1*29.1-33.5*33.5+L*L)/(2*L);
                FVector Upper=Aim*A+Bias*sqrt(FMath::Max(0.,29.1*29.1-A*A));
                Arm=FQuat::FindBetweenNormals(FVector::DownVector,Upper.GetSafeNormal());
                Wrist=FQuat::FindBetweenNormals(FVector::DownVector,(Aim*L-Upper).GetSafeNormal());
            }
            Put(8+i,Shoulder,Arm);
            Put(10+i,Shoulder+Arm.RotateVector(FVector(0,0,-29.1)),Wrist);
        }
    }
    FRotator View(Tilt,Look,0);
    FVector Focus(0,0,Fly?20:Row?81:142);
    auto Eye=FirstPerson?FVector(21,0,Fly?12:Row?106:166):Focus-View.Vector()*Zoom*(Fly?484:Row?605:414);
    if(!FirstPerson) {
        const FVector WorldEye=GetActorTransform().TransformPosition(Eye);
        const double MinHeight=FMath::Max(0.,FloorAt(WorldEye))+31-GetActorLocation().Z;
        Eye.Z=FMath::Max(Eye.Z,MinHeight);
        View=(Focus-Eye).Rotation();
    }
    Camera->SetRelativeLocationAndRotation(Eye,View);
}
FString ABayouGuide::Instructions() const {
    if(HiddenUI) return {};
    if(State==Mode::Flight) return TEXT("W S   Glide     A D   Turn     Space / Shift   Altitude     F   Land     B   Pirogue");
    if(State==Mode::Walking) return TEXT("W S   Walk     A D   Turn     Shift   Run     F   Heron     B   Pirogue");
    return TEXT("W S   Paddle     A D   Turn     E   Go ashore near bank     F   Heron     V   View     H   Hide");
}
void ABayouHUD::DrawHUD() {
    Super::DrawHUD();
    auto* Guide=Cast<ABayouGuide>(GetOwningPawn());
    if(!Canvas || !Guide) return;
    FString Line=Guide->Instructions();
    if(Line.IsEmpty()) return;
    auto* Font=GEngine->GetMediumFont();
    float W,H;
    float Scale=FMath::Clamp(Canvas->SizeX/1200.f,.65f,1.5f);
    GetTextSize(Line,W,H,Font,Scale);
    DrawRect(FLinearColor(.009,.014,.012,.66),.5f*(Canvas->SizeX-W)-15,Canvas->SizeY-H-38,W+30,H+18);
    DrawText(Line,FLinearColor(.91,.86,.68),.5f*(Canvas->SizeX-W),Canvas->SizeY-H-29,Font,Scale);
}
